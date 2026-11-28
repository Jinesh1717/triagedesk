import json
import re
import html
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Union
from app.tools.base import BaseTool, ToolValidationError
from app.models.events import NormalisedEvent, LogSource

class ParseLogTool(BaseTool):
    name = "parse_log"
    description = "Parses and normalises a raw log or alert into a standard NormalisedEvent."

    def run(self, raw: Union[str, Dict[str, Any]]) -> NormalisedEvent:
        if raw is None:
            raise ToolValidationError("Raw log cannot be None")

        data: Dict[str, Any] = {}
        raw_str = ""

        if isinstance(raw, dict):
            data = raw
            raw_str = json.dumps(raw)
        elif isinstance(raw, str):
            trimmed = raw.strip()
            if not trimmed:
                raise ToolValidationError("Raw log string cannot be empty or whitespace only")
            raw_str = trimmed

            # Try parsing as JSON first
            if trimmed.startswith("{") and trimmed.endswith("}"):
                try:
                    data = json.loads(trimmed)
                except json.JSONDecodeError as e:
                    raise ToolValidationError(f"Invalid JSON log format: {str(e)}")
            else:
                # Fallback to key-value / syslog parser
                data = self._parse_syslog_or_kv(trimmed)
        else:
            raise ToolValidationError(f"Expected str or dict for raw log, got {type(raw).__name__}")

        # Sanitize raw text to prevent XSS
        sanitized_msg = html.escape(data.get("message") or raw_str[:500])

        # Resolve log source
        source_str = str(data.get("source_type") or data.get("source") or "generic").lower()
        source_type = LogSource.GENERIC
        for src in LogSource:
            if src.value in source_str:
                source_type = src
                break

        # Generate unique event id
        event_id = str(data.get("id") or f"evt-{uuid.uuid4().hex[:8]}")

        # Resolve timestamp
        ts = data.get("timestamp") or data.get("time") or datetime.now(timezone.utc).isoformat()

        # Determine event type
        event_type = str(data.get("event_type") or data.get("action") or data.get("type") or "unknown_activity")

        return NormalisedEvent(
            id=event_id,
            timestamp=ts,
            source_type=source_type,
            event_type=event_type,
            source_ip=data.get("source_ip") or data.get("src_ip"),
            source_port=int(data["source_port"]) if data.get("source_port") and str(data["source_port"]).isdigit() else None,
            destination_ip=data.get("destination_ip") or data.get("dest_ip") or data.get("dst_ip"),
            destination_port=int(data["destination_port"]) if data.get("destination_port") and str(data["destination_port"]).isdigit() else None,
            user=data.get("user") or data.get("username") or data.get("account"),
            host=data.get("host") or data.get("hostname") or data.get("device_name"),
            domain=data.get("domain") or data.get("query_domain") or data.get("url_domain"),
            file_hash=data.get("file_hash") or data.get("sha256") or data.get("hash"),
            process_name=data.get("process_name") or data.get("process") or data.get("image"),
            command_line=data.get("command_line") or data.get("cmdline"),
            status=data.get("status") or data.get("result"),
            bytes_transferred=int(data.get("bytes_transferred") or data.get("bytes") or 0),
            raw_message=sanitized_msg,
            metadata={k: v for k, v in data.items() if k not in {
                "id", "timestamp", "source_type", "event_type", "source_ip",
                "destination_ip", "user", "host", "domain", "file_hash"
            }}
        )

    def _parse_syslog_or_kv(self, text: str) -> Dict[str, Any]:
        result: Dict[str, Any] = {"message": text}
        # Match key=value or key="value with spaces"
        kv_pairs = re.findall(r'(\w+)=(?:"([^"]*)"|([^\s]+))', text)
        for key, val1, val2 in kv_pairs:
            result[key] = val1 if val1 else val2
        return result
