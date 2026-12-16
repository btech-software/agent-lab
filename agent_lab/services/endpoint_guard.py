import ipaddress
import socket
from urllib.parse import urlparse

from agent_lab.domain.exceptions.base import InvalidFieldError


def validate_integration_endpoint(url: str, allow_private: bool) -> None:
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError:
        raise InvalidFieldError("api_endpoint", "invalid url format")
    if parsed.scheme not in ("http", "https") or not hostname:
        raise InvalidFieldError("api_endpoint", "invalid url format")
    if allow_private:
        return
    if parsed.scheme != "https":
        raise InvalidFieldError("api_endpoint", "must use https")
    try:
        results = socket.getaddrinfo(hostname, port or 443, proto=socket.IPPROTO_TCP)
    except socket.gaierror:
        raise InvalidFieldError("api_endpoint", "host does not resolve")
    for result in results:
        ip = ipaddress.ip_address(result[4][0])
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        if not ip.is_global:
            raise InvalidFieldError("api_endpoint", "resolves to a non-public address")
