# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Essential Commands

### Development Setup

- `uv sync` - Set up Python environment and install dependencies
- `just` - List all available recipes/commands

### Code Quality and Testing

- `just lint` - Run all linters (ruff-check, ruff-format-check, mypy, vulture) at once
- `just format` - Run all auto-formatting tools
- `just test` - Run unit tests with pytest
- `just ruff-check` - Check Python code style
- `just mypy` - Type checking
- `just vulture` - Dead code analysis
- `just clean` - Remove artifact files

### Data Generation

- `uv run src/main.py` - Generate the main XML file (data_daschland.xml) (runs data processing and xmllib)

### DSP-API Upload

Local upload:

```bash
dsp-tools create daschland.json
dsp-tools xmlupload -u daschland@admin.dasch.swiss -p "$DSP_USER_PASSWORD" data_daschland.xml
```

See README.md for information on manual dev server uploads and automatic stage deployments.

### DSP Playground (0802) on Demo

`.github/workflows/recreate-playground-on-demo.yml` resets the DSP Playground on demo.
It runs on `workflow_dispatch` only: no schedule, no change detection, no portal-link PR.

The playground is the Alice data under another project identity.
No 0802 files are committed.
`uv run python -m src.demo_upload derive-playground --out-dir <dir>` (`src/demo_upload/playground.py`)
derives `playground.json` and `data_playground.xml` from `data/output/` at run time.
Only these fields change:
shortcode `0802`, shortname `playground`, longname, description, and the project admin account.
The values are in `src/demo_upload/config.py`.

The workflow does these steps in this order:

1. Derive the files. This step comes first, so a failure leaves 0802 on demo intact.
2. Erase 0802: `uv run python -m src.demo_upload --shortcode 0802 erase` (SystemAdmin `dasch@dasch.swiss`).
3. `dsp-tools create` as `dasch@dasch.swiss`.
4. `dsp-tools xmlupload` as `playground@admin.dasch.swiss`, from the repo root,
   because the bitstream paths are relative to it.
5. Write the new project URL into the run summary.

User accounts:

- dsp-tools requires `<shortname>@admin.dasch.swiss` as project admin on prod-like servers.
  Thus the derived JSON replaces `daschlandAdmin` with `playgroundAdmin` / `playground@admin.dasch.swiss`.
- `create` sets `DSP_USER_PASSWORD` only on users that it creates.
  An erase does not delete user accounts, so later runs reuse the existing account and its password.
  If that password ever differs from `DSP_USER_PASSWORD`, the upload fails after the erase,
  and the playground stays empty.
- Alice, Caterpillar, WhiteRabbit, and CheshireCat already exist through 0854.
  `create` reuses them and adds them as members of 0802.

Required GitHub secrets: `DSP_USER_PASSWORD` and `DASCH_USER_PW_PROD`.

## DSP-TOOLS Overview

DSP-TOOLS is the command-line interface for the DaSCH Service Platform.
This project heavily relies on DSP-TOOLS for data model creation and upload workflows.

### Key DSP-TOOLS Commands Used

1. **Create JSON project definition**: `dsp-tools excel2json` converts Excel files into a JSON file.
  This is a pure restructuring, the information stays the same.
2. **Data Model Creation**: `dsp-tools create` establishes the data model from the JSON file on the DSP server.
3. **Validation**: `dsp-tools validate-data` validates the XML data against the data model on the server.
4. **Data Upload**: `dsp-tools xmlupload` populates the project with resources and metadata defined in the XML file.

### Important DSP-TOOLS Notes

- Creates `id2iri_mapping_[timestamp].json` files during xmlupload, to map IDs of the XML to IRIs on the DSP server
- Supports both local DSP instances and remote servers
- For project creation and data upload, authentication is always required on remote servers
- XML files must conform to the ontology/data model structure defined in the JSON file

## Development Workflow

### Pull Request Reviews

PRs in this repository are typically reviewed by:

- [@Notheturtle](https://github.com/Notheturtle)
- [@jnussbaum](https://github.com/jnussbaum)
- [@Nora-Olivia-Ammann](https://github.com/Nora-Olivia-Ammann)

## Architecture Overview

This is a DaSCH Service Platform (DSP) example project called "Alice in DaSCHland"
that demonstrates data modeling and upload workflows.
The project converts multimedia and metadata about Lewis Carroll's Alice books
into formats suitable for the DSPplatform.

### Core Data Flow

1. **Spreadsheets** (`data/raw/`) contain structured data for different resource types
2. **Conversion path**: `src/xmllib/` uses dsp-tools xmllib for XML generation
3. **Output**: Generated files (JSON + XML) for upload to DSP-API servers
4. **Mirror**: NodeGoat CSV files (`data/processed`) are automatically updated for parallel project

### Key Components

- **Resource Types**: Archive, Audio, AudioSegment, Book, BookChapter, BookCover, BookEdition, Character,
  Documentation, Event, Image, Location, Material, Region, Video, VideoSegment
- **Data Sources**: Excel spreadsheets in `data/raw/`
- **Multimedia Files**: Organized in `data/multimedia/` by type (audio, image, video, etc.)
- **Ontology**: Defined in `data/daschland_ontology/` Excel files, compiled to `data/output/daschland.json`

### Important Notes

- Requires Git LFS for large multimedia files
- Uses uv for Python environment management
- ExifTool required for metadata extraction
- NodeGoat files are automatically updated when running main XML generation
