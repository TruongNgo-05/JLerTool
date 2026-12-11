v2.1 Compatibility patch: Python 3.8 syntax compatibility (not tested on actual Python 3.8). Python 3.12 recommended. Existing .venv can be reused.

JLER TOOLBOX v2.0 — 16 MODULE
===========================
Windows 10/11, Python 3.10–3.12 recommended (with Tk). No administrator rights required for core utilities.

1. Unzip the entire archive. Open JLer_Toolbox_v2 and double-click RUN.cmd.
   First run creates .venv and installs dependencies using internet access.
   Alternatively: open the folder in VS Code and run .\RUN.cmd from PowerShell.
2. Search or filter tools by category on the home page. Select files/folders (drag-drop if tkinterdnd2 is available), choose output, and run.
3. Results use new subdirectories under %USERPROFILE%\JLer_Output by default. Inputs are not overwritten. API Tester sends requests; Dev Launcher and GiaiMaDeKT launch trusted programs only after confirmation.
4. Optional Windows build: run BUILD_EXE.cmd after installing dependencies with RUN.cmd. Keep the entire dist\JLer_Toolbox folder together. EXE build has not been tested on Windows here.

16 MODULES
01 Quiz Converter: DOCX/PDF/XLSX/TXT -> JSON/JS/TXT and images; flags invalid/duplicate questions. Does not solve missing answers. Scanned PDFs require OCR first; review OCR text.
02 PDF Tools: merge, split per page, extract embedded images.
03 Excel Cleaner: remove duplicate/blank rows; values only, not formulas, formatting, macros or images.
04 Source Analyzer: static heuristic source stats and markers, not a security audit.
05 Image Studio: resize and convert images (first frame for animated images).
06 Duplicate Finder: exact SHA256 matches; report only.
07 Disk Analyzer: folder totals and largest files; report only.
08 GiaiMaDeKT: integration launcher for previously supplied JLer_GiaiMaDeKT.exe. Compile the separate GiaiMaDeKT v2 source on Windows and select that trusted executable in Toolbox. It opens separately. No external binary is bundled here; do not select exam executables. Only convert authorized study materials. The old converter's accuracy and executable safety must be checked independently.
09 Word Formatter: DOCX copies, Times New Roman 13 by default, margins left 3 cm others 2 cm, 1.5 line spacing for Normal/Body Text. Keeps existing contents, images and tables; no new TOC/cover or header/footer rewriting.
10 Database Generator: subset of MySQL CREATE TABLE statements, single-column primary keys. Generates 4 Java source files/table (JPA Entity, Repository, Service, Controller) for an existing Spring Boot 3 project. Foreign keys remain scalar values; no DTO/auth/validation/relationships or full app. Review generated code and secure it before deploying. Unsupported tables skipped/reported. Java compilation not tested.
11 Documentation Generator: draft README, source statistics, relative Spring mapping paths; verify prefixes and business rules manually. No automatic ERD/use-case diagram in this version.
12 API Tester: authorized HTTP(S) endpoints only. GET/HEAD/POST/PUT/PATCH/DELETE; JSON headers, body; 15-second timeout; no redirect; saves status and up to 1 MiB response. Does not store request headers. Response may contain sensitive data, so protect output. No Swagger import or batch testing yet.
13 Project Cleaner: clean source ZIP excluding cache/build dirs and common secret filenames. Never deletes source. Output must be outside project. Does not guarantee all secrets removed; review ZIP before sharing.
14 Video Factory: batch images -> vertical MP4, shared text caption and optional shared audio. Needs FFmpeg with libx264 available in PATH or selected manually. One image per video; not automatic editing of existing video. Use media you have rights to. Font Arial on Windows, DejaVu Sans on Linux.
15 OCR: images or PDF pages -> TXT. Install Tesseract OCR separately with eng/vie traineddata; choose tesseract.exe or put it on PATH. Default language vie+eng. Review output, especially formulas, tables and Vietnamese diacritics.
16 Dev Launcher: choose trusted project directory, run one preset npm run dev / mvn spring-boot:run / docker compose up. Requires corresponding installed tool in PATH. On Windows opens a separate console; Ctrl+C to stop. No multi-project orchestration yet.

OPTIONAL TOOLS
FFmpeg, Tesseract OCR and GiaiMaDeKT are not bundled. Install only from trusted sources. For Vietnamese OCR check `tesseract --list-langs` includes vie. For video check `ffmpeg -version`. For Dev Launcher install Node/npm, Maven or Docker as needed; verify their commands in terminal.

TESTS
self_test.py checks the 7 original module engines using synthetic files.
self_test_v2.py checks additions with synthetic local files, local HTTP server and mocked dev launcher. The test uses a Linux font path; run in the supplied test environment or adapt font path on Windows. See TEST_RESULTS.txt. No GUI/Windows .exe build test; no original exam executable run. OCR English tested only; video sample without audio. GiaiMaDeKT wrong-filename rejection tested; actual Windows launch and conversion not tested.

SOURCE
app.py, modules.py, converter.py, quiz_app.py: retained v1 core (home updated for search/filter and 16 modules).
extra_modules.py: new module engines.
extra_ui.py: new module UI routing.
RUN.cmd, BUILD_EXE.cmd, requirements.txt: startup and packaging.
