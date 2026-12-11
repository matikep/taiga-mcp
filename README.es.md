# taiga-mcp

[🇬🇧 English](README.md) | 🇪🇸 **Español**

Servidor [MCP](https://modelcontextprotocol.io) para [Taiga](https://taiga.io). Con él, Claude (u otro cliente MCP) puede consultar y gestionar los proyectos y las historias de usuario de un Taiga en la nube o propio.

## Herramientas

| Herramienta | Qué hace |
|---|---|
| `list_projects` | Proyectos donde eres miembro |
| `project_info` | Estados del kanban e integrantes (user id, nombre, email) |
| `list_userstories` | Historias de un proyecto, con filtros por estado, asignado o tags |
| `get_userstory` | Detalle de una historia por su número `#ref` |
| `create_userstory` | Crea una historia (asunto, descripción, estado, asignado, tags) |
| `update_userstory` | Cambia estado, asignado, asunto, descripción, tags o fecha; agrega comentarios |
| `taiga_get` | Lectura libre (solo GET) del resto de la API: tasks, issues, épicas… |

## Requisitos

[uv](https://docs.astral.sh/uv/) (`brew install uv`, o ver su web). uv instala Python y las dependencias por su cuenta.

## Configuración

| Variable | Obligatoria | Descripción |
|---|---|---|
| `TAIGA_URL` | sí | URL de tu Taiga. En la nube: `https://api.taiga.io`. Si no termina en `/api/v1`, se agrega. |
| `TAIGA_USER` + `TAIGA_PASS` | una de las dos | Usuario (o email) y contraseña de Taiga |
| `TAIGA_TOKEN` | una de las dos | Token de autenticación, para cuentas que entran con GitHub u otro proveedor y no tienen contraseña |
| `TAIGA_INSECURE` | no | `1` para no verificar el certificado TLS (servidores con certificado autofirmado). Úsalo solo en tu red de confianza. |

## Instalación en Claude Code

```bash
claude mcp add taiga --scope user \
  -e TAIGA_URL=https://taiga.example.org \
  -e TAIGA_USER=tu_usuario \
  -e TAIGA_PASS=tu_clave \
  -- uvx --from git+https://github.com/matikep/taiga-mcp taiga-mcp
```

## Instalación en Claude Desktop

En `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "taiga": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/matikep/taiga-mcp", "taiga-mcp"],
      "env": {
        "TAIGA_URL": "https://taiga.example.org",
        "TAIGA_USER": "tu_usuario",
        "TAIGA_PASS": "tu_clave"
      }
    }
  }
}
```

> Las credenciales quedan en texto plano en la configuración del cliente. Si puedes, usa una cuenta con los permisos justos.

## Ejemplos de uso

- "Lista las tarjetas de *mi-proyecto* asignadas a Ana"
- "Crea una historia 'Revisar extintores' con el tag Inspección y asígnala a Pedro"
- "Mueve la #12 a En curso y comenta que ya se pidió el material"

## Desarrollo

```bash
uv run --with pytest pytest     # pruebas sin red
uv run taiga-mcp                # arranca el servidor por stdio
```

## Licencia

MIT
