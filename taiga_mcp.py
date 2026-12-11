# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.2,<2"]
# ///
"""MCP server for Taiga (taiga.io cloud or self-hosted).

Env:
  TAIGA_URL        Taiga URL, e.g. https://api.taiga.io or https://taiga.example.org
                   (/api/v1 is appended if missing)
  TAIGA_USER       Taiga username or email   } either user + password
  TAIGA_PASS       Taiga password            }
  TAIGA_TOKEN      Taiga auth token          } or a token
  TAIGA_INSECURE   "1" to skip TLS verification (self-signed certs, like curl -k)
"""
import json
import os
import ssl
import urllib.error
import urllib.parse
import urllib.request

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("taiga")
_token: str | None = None


def _base() -> str:
    url = os.environ.get("TAIGA_URL", "").rstrip("/")
    if not url:
        raise RuntimeError("Falta TAIGA_URL en el entorno del servidor MCP")
    return url if url.endswith("/api/v1") else url + "/api/v1"


def _raw(method: str, path: str, body: dict | None = None, auth: bool = True) -> object:
    headers = {"Content-Type": "application/json", "x-disable-pagination": "True"}
    if auth:
        headers["Authorization"] = f"Bearer {_login()}"
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(_base() + path, data=data, method=method, headers=headers)
    insecure = os.environ.get("TAIGA_INSECURE") == "1"
    ctx = ssl._create_unverified_context() if insecure else None
    with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
        text = resp.read().decode()
        return json.loads(text) if text else None


def _login(force: bool = False) -> str:
    global _token
    if _token and not force:
        return _token
    user, pwd = os.environ.get("TAIGA_USER"), os.environ.get("TAIGA_PASS")
    static = os.environ.get("TAIGA_TOKEN")
    if static and not (force and user and pwd):
        if force:
            raise RuntimeError("TAIGA_TOKEN inválido o vencido")
        _token = static
        return _token
    if not user or not pwd:
        raise RuntimeError("Define TAIGA_USER y TAIGA_PASS (o TAIGA_TOKEN) en el entorno del servidor MCP")
    res = _raw("POST", "/auth", {"type": "normal", "username": user, "password": pwd}, auth=False)
    _token = res["auth_token"]
    return _token


def api(method: str, path: str, body: dict | None = None, params: dict | None = None) -> object:
    if params:
        clean = {k: v for k, v in params.items() if v is not None}
        path += ("&" if "?" in path else "?") + urllib.parse.urlencode(clean)
    try:
        try:
            return _raw(method, path, body)
        except urllib.error.HTTPError as e:
            if e.code != 401:
                raise
            _login(force=True)  # token expired: one retry
            return _raw(method, path, body)
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        raise RuntimeError(f"Taiga {method} {path} -> HTTP {e.code}: {detail}") from None


def _project_id(slug: str) -> int:
    return api("GET", "/projects/by_slug", params={"slug": slug})["id"]


def _story(slug: str, ref: int) -> dict:
    return api("GET", "/userstories/by_ref", params={"project__slug": slug, "ref": ref})


def _brief(us: dict) -> dict:
    info = us.get("status_extra_info") or {}
    who = us.get("assigned_to_extra_info") or {}
    return {
        "ref": us["ref"],
        "subject": us["subject"],
        "status": info.get("name"),
        "assigned_to": who.get("full_name_display"),
        "tags": [t[0] if isinstance(t, list) else t for t in us.get("tags") or []],
        "due_date": us.get("due_date"),
    }


@mcp.tool()
def list_projects() -> list[dict]:
    """Proyectos de Taiga donde soy miembro (id, slug, nombre)."""
    me = api("GET", "/users/me")
    return [{"id": p["id"], "slug": p["slug"], "name": p["name"]}
            for p in api("GET", "/projects", params={"member": me["id"]})]


@mcp.tool()
def project_info(project_slug: str) -> dict:
    """Estados de historias de usuario e integrantes (user id, nombre, email) de un proyecto."""
    pid = _project_id(project_slug)
    statuses = api("GET", "/userstory-statuses", params={"project": pid})
    members = api("GET", "/memberships", params={"project": pid})
    return {
        "project_id": pid,
        "statuses": [{"id": s["id"], "name": s["name"], "order": s["order"]}
                     for s in sorted(statuses, key=lambda s: s["order"])],
        "members": [{"user_id": m.get("user"), "name": m.get("full_name"),
                     "email": m.get("email") or m.get("user_email"), "role": m.get("role_name")}
                    for m in members],
    }


@mcp.tool()
def list_userstories(project_slug: str, status_id: int | None = None,
                     assigned_to: int | None = None, tags: str | None = None) -> list[dict]:
    """Historias de usuario (tarjetas) de un proyecto. Filtros opcionales: status_id, assigned_to (user id), tags (separados por coma)."""
    pid = _project_id(project_slug)
    stories = api("GET", "/userstories", params={
        "project": pid, "status": status_id, "assigned_to": assigned_to, "tags": tags})
    return [_brief(us) for us in stories]


@mcp.tool()
def get_userstory(project_slug: str, ref: int) -> dict:
    """Detalle de una historia por su número (#ref), incluida la descripción."""
    us = _story(project_slug, ref)
    return {**_brief(us), "id": us["id"], "version": us["version"], "description": us.get("description")}


@mcp.tool()
def create_userstory(project_slug: str, subject: str, description: str = "",
                     status_id: int | None = None, assigned_to: int | None = None,
                     tags: list[str] | None = None) -> dict:
    """Crea una historia de usuario (tarjeta). assigned_to es un user id (ver project_info)."""
    body = {"project": _project_id(project_slug), "subject": subject, "description": description,
            "status": status_id, "assigned_to": assigned_to, "tags": tags or []}
    return _brief(api("POST", "/userstories", {k: v for k, v in body.items() if v is not None}))


@mcp.tool()
def update_userstory(project_slug: str, ref: int, subject: str | None = None,
                     description: str | None = None, status_id: int | None = None,
                     assigned_to: int | None = None, tags: list[str] | None = None,
                     due_date: str | None = None, comment: str | None = None) -> dict:
    """Modifica una historia por #ref: estado, asignado, asunto, descripción, tags, fecha (YYYY-MM-DD) y/o agrega un comentario."""
    us = _story(project_slug, ref)
    changes = {"subject": subject, "description": description, "status": status_id,
               "assigned_to": assigned_to, "tags": tags, "due_date": due_date, "comment": comment}
    body = {k: v for k, v in changes.items() if v is not None}
    if not body:
        raise ValueError("No hay cambios que aplicar")
    body["version"] = us["version"]  # Taiga's optimistic locking
    return _brief(api("PATCH", f"/userstories/{us['id']}", body))


@mcp.tool()
def taiga_get(path: str, params: dict | None = None) -> object:
    """Lectura libre de la API de Taiga (solo GET), p. ej. path='/tasks', params={'project': 3}. Para lo que no cubren las otras herramientas."""
    if not path.startswith("/"):
        path = "/" + path
    return api("GET", path, params=params)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
