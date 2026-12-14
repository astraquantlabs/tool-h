from __future__ import annotations
import ipaddress, socket, urllib.error, urllib.parse, urllib.request

HEADERS={"strict-transport-security":"Enforces HTTPS in browsers.","content-security-policy":"Restricts resource loading.","x-content-type-options":"Reduces MIME sniffing.","referrer-policy":"Controls referrer disclosure.","permissions-policy":"Restricts browser features."}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl): return None

def validate_public_url(value:str)->str:
    parsed=urllib.parse.urlsplit(value.strip())
    if parsed.scheme not in {"http","https"} or not parsed.hostname: raise ValueError("Provide a complete HTTP or HTTPS URL.")
    if parsed.username or parsed.password: raise ValueError("URLs containing credentials are not accepted.")
    host=parsed.hostname
    try: addresses=[ipaddress.ip_address(host)]
    except ValueError:
        try: addresses=[ipaddress.ip_address(row[4][0]) for row in socket.getaddrinfo(host,parsed.port or (443 if parsed.scheme=="https" else 80),type=socket.SOCK_STREAM)]
        except (OSError,ValueError) as exc: raise ValueError("Hostname could not be resolved.") from exc
    if not addresses or any(not address.is_global for address in addresses): raise ValueError("Only publicly routable destinations are accepted.")
    return urllib.parse.urlunsplit((parsed.scheme,parsed.netloc,parsed.path or "/",parsed.query,""))

def inspect_headers(url:str,timeout:float=5.0)->dict[str,object]:
    safe=validate_public_url(url); opener=urllib.request.build_opener(NoRedirect())
    request=urllib.request.Request(safe,headers={"User-Agent":"TOOL-H-Defensive-Audit/2.0"},method="HEAD")
    try:
        with opener.open(request,timeout=timeout) as response: headers={k.lower():v for k,v in response.headers.items()}; status=response.status
    except urllib.error.HTTPError as exc: headers={k.lower():v for k,v in exc.headers.items()}; status=exc.code
    except (urllib.error.URLError,TimeoutError,OSError) as exc: raise ValueError(f"HTTP check failed: {exc}") from exc
    return {"status":status,"url":safe,"headers":{k:{"present":k in headers,"description":v} for k,v in HEADERS.items()}}
