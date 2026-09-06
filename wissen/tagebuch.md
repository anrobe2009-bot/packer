# Tagebuch packer

- 2026-09-06 Baufehler untersucht, nichts geändert: Die Endkontrolle im fertigen Archiv bricht ab, weil `_geheim_grund()` den Teilstring "_credentials" auch bei Fremdcode wie `mcp/client/auth/extensions/client_credentials.py` als Zugangsdaten wertet, statt Quelltextdateien (.py) davon auszunehmen.
- 2026-09-06 [OFFEN] Regel in `packer.py` (GEHEIM_TEILE-Prüfung, Zeile ~3775) muss Quelltext-Endungen ausnehmen, damit `mcp` gepackt werden kann.
