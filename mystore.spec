# mystore.spec  —  PyInstaller build spec for MyStore Django app
# Run on Windows with:  pyinstaller mystore.spec --clean

import os
from pathlib import Path
from PyInstaller.utils.hooks import collect_all, collect_submodules, collect_data_files

block_cipher = None

# ── Collect google.generativeai (has many sub-packages and .proto data files) ──
genai_datas, genai_binaries, genai_hiddenimports = collect_all('google.generativeai')
genai_lang_datas, genai_lang_binaries, _ = collect_all('google.ai.generativelanguage')
api_core_datas, api_core_binaries, api_core_hidden = collect_all('google.api_core')
auth_datas, auth_binaries, auth_hidden = collect_all('google.auth')
proto_datas, proto_binaries, proto_hidden = collect_all('proto')
grpc_datas, grpc_binaries, grpc_hidden = collect_all('grpc')

# ── Project data files to bundle ──
datas = [
    # Django app templates
    ('mystoreapp/templates', 'mystoreapp/templates'),
    # Django app static files
    ('mystoreapp/static',    'mystoreapp/static'),
    # Migration files (must be importable AND present as data)
    ('mystoreapp/migrations', 'mystoreapp/migrations'),
    # Entire project package
    ('mystoreproject',       'mystoreproject'),
    # Entire app package (source files)
    ('mystoreapp',           'mystoreapp'),
    # SQLite database with existing data
    ('db.sqlite3',           '.'),
]

# Merge collected data from third-party packages
datas += genai_datas + genai_lang_datas + api_core_datas + auth_datas + proto_datas + grpc_datas

# ── Hidden imports Django needs at runtime ──
hiddenimports = [
    # Django contrib apps
    'django.contrib.admin',
    'django.contrib.admin.apps',
    'django.contrib.admin.migrations',
    'django.contrib.auth',
    'django.contrib.auth.apps',
    'django.contrib.auth.migrations',
    'django.contrib.contenttypes',
    'django.contrib.contenttypes.apps',
    'django.contrib.contenttypes.migrations',
    'django.contrib.sessions',
    'django.contrib.sessions.apps',
    'django.contrib.sessions.migrations',
    'django.contrib.messages',
    'django.contrib.messages.apps',
    'django.contrib.staticfiles',
    'django.contrib.staticfiles.apps',
    'django.contrib.staticfiles.finders',
    # Template system
    'django.template.backends.django',
    'django.template.loaders.app_directories',
    'django.template.loaders.filesystem',
    'django.template.context_processors',
    # Management
    'django.core.management',
    'django.core.management.commands.runserver',
    'django.core.management.commands.migrate',
    # Database
    '_sqlite3',
    'sqlite3',
    # Our app
    'mystoreapp',
    'mystoreapp.views',
    'mystoreapp.models',
    'mystoreapp.admin',
    'mystoreapp.apps',
    'mystoreapp.urls',
    'mystoreapp.migrations',
    # Third-party
    'markdown',
    'razorpay',
    'requests',
    'grpc',
    'grpc._channel',
    'grpc._server',
    'cryptography',
    'pydantic',
]

# Add auto-collected hidden imports
hiddenimports += (
    genai_hiddenimports
    + api_core_hidden
    + auth_hidden
    + proto_hidden
    + grpc_hidden
    + collect_submodules('mystoreapp.migrations')
    + collect_submodules('django.contrib.admin.migrations')
    + collect_submodules('django.contrib.auth.migrations')
    + collect_submodules('django.contrib.contenttypes.migrations')
    + collect_submodules('django.contrib.sessions.migrations')
)

# ── Analysis ──
a = Analysis(
    ['launcher.py'],
    pathex=['.'],
    binaries=genai_binaries + genai_lang_binaries + api_core_binaries + auth_binaries + proto_binaries + grpc_binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'numpy',
        'pandas',
        'PIL',
        'scipy',
        'IPython',
        'notebook',
        'pytest',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='MyStore',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,        # Shows console window — useful to see errors
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # icon='mystoreapp/static/mystoreapp/favicon.ico',  # Uncomment if you have an .ico icon
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='MyStore',
)
