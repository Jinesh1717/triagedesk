from enum import Enum
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from datetime import datetime

class LogSource(str, Enum):
    AUTH = "auth"
    FIREWALL = "firewall"
    ENDPOINT = "endpoint"
    WEB_WAF = "web_waf"
    DNS = "dns"
    GENERIC = "generic"

class NormalisedEvent(BaseModel):
    id: str = Field(..., description="Unique event identifier")
    timestamp: str = Field(..., description="ISO 8601 timestamp")
    source_type: LogSource = Field(..., description="Type of log source")
    event_type: str = Field(..., description="Normalised event action or type, e.g. login_failed, dns_query")
    source_ip: Optional[str] = None
    source_port: Optional[int] = None
    destination_ip: Optional[str] = None
    destination_port: Optional[int] = None
    user: Optional[str] = None
    host: Optional[str] = None
    domain: Optional[str] = None
    file_hash: Optional[str] = None
    process_name: Optional[str] = None
    command_line: Optional[str] = None
    status: Optional[str] = None  # success, failure, blocked, allowed
    bytes_transferred: Optional[int] = 0
    raw_message: str = Field(..., description="Sanitised original log message")
    metadata: Dict[str, Any] = Field(default_factory=dict)

class RawAlert(BaseModel):
    id: str
    timestamp: str
    source: str
    raw_payload: str
    format: str = "json"  # json, syslog, cef, csv

class ExtractedIOCs(BaseModel):
    ips: List[str] = Field(default_factory=list)
    domains: List[str] = Field(default_factory=list)
    hashes: List[str] = Field(default_factory=list)
    users: List[str] = Field(default_factory=list)
    hosts: List[str] = Field(default_factory=list)
