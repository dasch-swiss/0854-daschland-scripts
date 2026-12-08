"""Static configuration for the demo-server re-upload automation."""

# DSP demo server
DEMO_API_URL = "https://api.demo.dasch.swiss"
DEMO_APP_URL = "https://app.demo.dasch.swiss"

# The "Alice in DaSCHland" project
PROJECT_SHORTCODE = "0854"

# The "DSP Playground" project: the Alice data under its own project identity
PLAYGROUND_SHORTCODE = "0802"
PLAYGROUND_SHORTNAME = "playground"
PLAYGROUND_LONGNAME = "DSP Playground"
PLAYGROUND_DESCRIPTION_EN = (
    "<b>Dataset License:</b><br/>\n\n"
    '<a href="https://creativecommons.org/licenses/by/4.0/deed.de" target="_blank">CC BY 4.0</a><br/><br/> \n\n'
    "DSP Playground using the data from showcase project Alice in DaSCHland. "
    "Feel free to experiment, add, modify and delete data."
)
# dsp-tools requires the account '<shortname>@admin.dasch.swiss' as project admin on prod-like servers
DASCHLAND_ADMIN_EMAIL = "daschland@admin.dasch.swiss"
PLAYGROUND_ADMIN_USERNAME = "playgroundAdmin"
PLAYGROUND_ADMIN_EMAIL = "playground@admin.dasch.swiss"
PLAYGROUND_ADMIN_GIVEN_NAME = "Playground"

# Source files of the Alice project, relative to the repo root
DASCHLAND_JSON = "data/output/daschland.json"
DASCHLAND_XML = "data/output/data_daschland.xml"

# SystemAdmin account that authorizes the erase and create operations on demo
SYSADMIN_EMAIL = "dasch@dasch.swiss"

# dsp-repository holds the metadata behind the portal page, including the link to the demo project
REPOSITORY_REPO = "dasch-swiss/dsp-repository"
# Last known location of the project metadata file; re-resolved by file name if it moved
REPOSITORY_PROJECT_FILE = "areas/access/dpe/server/data/projects/0854_daschland.json"

# Timeout in seconds for every outgoing HTTP request
HTTP_TIMEOUT = 30
