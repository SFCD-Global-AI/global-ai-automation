# An add-on for existing and future projects

This toolkit does not try to replace your stack. It plugs into projects
that already exist and projects that will be created later:

- **Any Python app** imports recipes and gets plain dicts back.
- **Any AI assistant** reads `export_manifest()`, `llms.txt`, `AGENTS.md`
  and MCP-style tool descriptions (`to_mcp_tool`).
- **Any web API** mounts recipes with OpenAPI fragments
  (`to_openapi_operation`) and exchanges webhook envelopes
  (`event_envelope` / `from_webhook`).
- **Any calendar** imports `.ics` events (`to_ics_event`).
- **Any robot/service** uses the safety layer: switches, approval box,
  audit chain, zones, supervisor handover.
- **Future contributors** add plugins through `plugin_interface()` and
  `register_recipe` without editing the core.

Stability promises: recipe names stay stable, the manifest is versioned,
changes are additive when possible, and deprecations are announced in
CHANGELOG.md before removal. Zero required dependencies keeps adoption
cheap for small projects and safe for large ones.
