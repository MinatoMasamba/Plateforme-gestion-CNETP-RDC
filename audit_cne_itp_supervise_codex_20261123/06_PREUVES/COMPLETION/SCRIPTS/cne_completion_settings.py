from config.settings_test import *
from pathlib import Path
BASE_DIR=Path('/tmp/cne_completion_runtime')
BASE_DIR.mkdir(parents=True,exist_ok=True)
DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':str(BASE_DIR/'runtime.sqlite3'),'TEST':{'NAME':':memory:'}}}
MEDIA_ROOT=BASE_DIR/'media'
LOGGING={'version':1,'disable_existing_loggers':False,'handlers':{'null':{'class':'logging.NullHandler'}},'root':{'handlers':['null'],'level':'WARNING'},'loggers':{'django':{'handlers':['null'],'propagate':False}}}
ALLOWED_HOSTS=['testserver','localhost','127.0.0.1']
GDRIVE_CLIENT_ID=GDRIVE_CLIENT_SECRET=GDRIVE_REFRESH_TOKEN=GDRIVE_ROOT_FOLDER_ID=''
GEMINI_API_KEY=GOOGLE_API_KEY=OPENAI_API_KEY=''
APPSTORE_PACKAGES_ROOT=BASE_DIR/'appstore'
CLIENT_DIAGNOSTICS_DIR=BASE_DIR/'diagnostics'
