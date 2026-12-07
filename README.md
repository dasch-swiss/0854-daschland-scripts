# daschland-scripts

This repository contains all data for the creation of the example project Alice in DaSCHland.
To upload the project, please follow the instructions in the upload protocol down below.

## Local Setup

Before cloning the repo, you need to install [Git LFS](https://git-lfs.com/).
This is because this repo contains files that are too big to be stored regularly in Git.

```bash
brew install git-lfs
git lfs install
```

We use [uv](https://docs.astral.sh/uv/) to set up Python and the virtual environment.
Install uv with:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Once you have cloned this repo, `cd` into it, and then get started with:

```bash
uv sync
source .venv/bin/activate
pre-commit install
```

This will select an appropriate Python interpreter
(or install it, if no suitable installation can be found).
Then it will create a virtual environment, and install the dependencies.

To execute the scripts, you'll also need [ExifTool](https://exiftool.org/):

```bash
brew install exiftool
```

If you want to use the handy `just` commands, you need to install it with

```bash
brew install just
```

Type `just` to get an overview of available recipes.

The JSON project definition defines user accounts which are created by `dsp-tools create`.
In order to keep their passwords secret, the JSON of this repo doesn't specify the passwords in the JSON.
Instead, you must set an environment variable in a `.env` file in your root directory.
This will become the password for all user accounts in the JSON file.
Before creating the project locally or on a DSP server, execute this in your terminal:

```bash
echo DSP_USER_PASSWORD="$(openssl rand -base64 32)" >> .env
```

(The `openssl rand` command generates a random character sequence. Every time you call it, its output is different.)

**Important:** Add these to your `.env` to ensure that the data XML does not contain randomly generated IDs.

```
XMLLIB_SORT_RESOURCES=true
XMLLIB_SORT_PROPERTIES=true
XMLLIB_AUTHORSHIP_ID_WITH_INTEGERS=true
```

## Project Structure

- `data` The folder containing the project data.
    - `daschland_ontology` The ontology folder containing the Excel files used to create the JSON ontology file.
    - `multimedia` The folder containing the multimedia data (video, audio, ...) for the project, in subfolders
      according to the project classes.
    - `output`:
        - `daschland.json` The JSON file containing the data model for the project.
        - `data_daschland.xml` The XML file containing the data for the project.
    - `processed` The folder containing all data to import the project.
    - `raw` The folder containing the raw data files of the project. Each resource class has a separate spreadsheet
      file.
- `documentation`
- `src` The folder containing the Python scripts for the project.
    - `helpers` The helper scripts containing custom functions.
    - `process_data` The scripts to process the files used for the import.
    - `xmllib` The scripts to generate the XML data file from the raw spreadsheets, using the library "dsp-tools
      xmllib".
- `test`: Unit tests and e2e tests
- `CLAUDE.md`: Instructions for Claude Code
- `justfile`: Shorthand commands
- `pyproject.toml` The Python project file containing all dependencies for the project.
- `uv.lock` The lock file for the project, which is used to create a virtual environment for the project.

## Create the Project JSON File

We use the `dsp-tools excel2json` command to generate the JSON file with the project definition.
If you want to update it, edit the Excel files in `data/daschland_ontology`.

After that, create the project JSON again with `just daschland-excel2json`.

## Process Data

Processing data can be executed either in two distinct steps or all at once.
See below for an overview of the separate steps.

To update the data and create the XML run:

```bash
just daschland-xmllib
```

Some log statements and infos will be printed to the console.
They are informational, and can be ignored.

### Update Source Data Only

The `src/process_data` scripts sync multimedia file metadata from `data/multimedia/`
into the raw spreadsheets in `data/raw/`.
Run this whenever any changes have been made, but you do not want to create the import XML yet.

```bash
uv run src/process_data/process_data_main.py
```

### Create the Import XML File

The XML file can be created as a separate step by running this command.

```bash
uv run src/main.py
```

## Upload Protocol

### Manual Uploads

To upload data to a DSP-API server, use the [`dsp-tools`](https://pypi.org/project/dsp-tools/) command line tool.
It is installed in the virtual environment.

#### Local

```bash
dsp-tools create data/output/daschland.json
dsp-tools xmlupload data/output/data_daschland.xml
```

#### Dev Server

To manually deploy to the dev server, trigger the GitHub Actions workflow `.github/workflows/create-on-dev.yml` from the Actions tab. This workflow runs the same `dsp-tools create` and `dsp-tools xmlupload` commands as local uploads but targets [app.dev.dasch.swiss](https://app.dev.dasch.swiss). Use this to test against a fresh dev environment when needed.

### Automatic Deployments

#### Stage Server

The "Alice in DaSCHland" project is a comprehensive showcase of DSP features. Testers modify its data on stage freely, assuming it will be reset periodically. Its predictable state on stage is the result of **two independent mechanisms**:

**1. Data reset (prod → stage mirror).** The stage database is reset by a separate, scheduled job in the [ops-deploy](https://github.com/dasch-swiss/ops-deploy) repository, which mirrors production onto stage: it purges the stage database and assets and restores the latest production backup. Because Alice is a showcase project that is not part of the production data, this mirror removes Alice from stage. The stage deployment itself does **not** delete any data.

**2. Alice (re)creation (this repo).** After every stage deployment, an ops-deploy Jenkins job triggers the GitHub Actions workflow (`.github/workflows/create-on-stage.yml`), which runs:
   - `dsp-tools create --exit-if-exists` — creates the project schema on `api.stage.dasch.swiss`. If the project already exists, the command exits with code `3` instead of continuing.
   - `dsp-tools xmlupload` — populates the project with data from the latest XML. This step is **skipped** when `create` reported that the project already existed (exit code `3`), so re-running the workflow cannot create duplicate resources.

Because the two mechanisms are not chained, Alice is recreated fresh on the first deployment after a prod → stage mirror has reset the database; on later deployments — where Alice is still present — the workflow skips the upload rather than duplicating data.

**Monitoring:** You can view the workflow execution results in the GitHub Actions tab, or check the deploy logs at [deploy.ops.dasch.swiss](https://deploy.ops.dasch.swiss/job/ops_deploy/job/dsp_stage_01_daschland/)

**User accounts used:**
- Project creation: `dasch@admin.dasch.swiss` (admin account)
- Data upload: `daschland@admin.dasch.swiss` (project admin account)

#### Demo Server

The demo server hosts a public showcase of the "Alice in DaSCHland" project. Unlike stage, the demo database is **not** reset by any external job, so this repository keeps demo in sync itself.

**How it works:** the workflow (`.github/workflows/recreate-on-demo.yml`) runs **every Monday afternoon** and can also be triggered manually from the Actions tab. It erases the project, recreates it from the latest JSON and XML, repoints the portal link (see below), and records the upload as a `demo-uploaded-<UTC timestamp>` git tag — which is both the marker the next run compares against and a history of which commit went live under which URL.

Because a re-upload erases the project and assigns it a **new URL**, the workflow only acts when the data in `data/output/` actually changed since the last upload — unless a manual run ticks the `force` input, which re-uploads regardless. Erasing needs the `ALLOW_ERASE_PROJECTS` feature enabled on demo, since `dsp-tools` cannot delete a project.

**The portal link.** As the URL changes with every upload, the workflow opens a pull request in [dsp-repository](https://github.com/dasch-swiss/dsp-repository) that repoints the "Discover Project Data" link on [repository.dasch.swiss/dpe/projects/0854](https://repository.dasch.swiss/dpe/projects/0854), with Daniela as reviewer and assignee.

- **At most one such pull request is ever open**, always showing the newest URL — a later re-upload updates it rather than opening a second one. No pull request at all means the link was already current.
- **It needs one human approval**; the automation cannot merge on its own.
- **It uses a DaSCH Bot GitHub App token, not the default `GITHUB_TOKEN`.** The latter is scoped to this repository, and the pull requests it creates do not trigger workflows, so the required checks on dsp-repository would never run.

**User accounts used:**
- Project erase & creation: `dasch@dasch.swiss` (SystemAdmin account)
- Data upload: `daschland@admin.dasch.swiss` (project admin account)

**Required GitHub secrets:** `DSP_USER_PASSWORD` and `DASCH_USER_PW_PROD`, plus the organisation-level `DASCH_BOT_APP_ID` and `DASCH_BOT_APP_PRIVATE_KEY` for the pull request in dsp-repository.

**Monitoring:** view the workflow execution results in the GitHub Actions tab.

#### DSP Playground on Demo

The DSP Playground (`0802`, shortname `playground`) on demo holds the same data as Alice in DaSCHland.
Users can change its data freely.

**How it works:** the workflow (`.github/workflows/recreate-playground-on-demo.yml`)
runs only when you start it by hand from the Actions tab ("Run workflow").
It does these steps:

1. It derives `playground.json` and `data_playground.xml` from the Alice files in `data/output/`
   (`uv run python -m src.demo_upload derive-playground --out-dir <dir>`).
   Only the shortcode, shortname, longname, description, and project admin account change.
2. It erases `0802` from demo.
3. It creates the project and uploads the data again.
4. It writes the new project URL into the run summary.

The workflow has no schedule, no change detection, and no portal-link pull request.

**User accounts used:**
- Project erase & creation: `dasch@dasch.swiss` (SystemAdmin account)
- Data upload: `playground@admin.dasch.swiss` (project admin account, username `playgroundAdmin`)

`create` sets `DSP_USER_PASSWORD` only on a user account that it creates.
An erase does not delete user accounts, so `create` reuses an existing `playground@admin.dasch.swiss`.
Thus that account on demo must have the username `playgroundAdmin` and the password `DSP_USER_PASSWORD`.
Otherwise, the upload fails after the erase, and the playground stays empty.

**Required GitHub secrets:** `DSP_USER_PASSWORD` and `DASCH_USER_PW_PROD`.
