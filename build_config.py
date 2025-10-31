"""
Build configuration for IELTS Platform
Defines build settings and dependencies
"""
import os

# Application information
APP_NAME = "IELTS Platform"
APP_VERSION = "2.0.0"
APP_AUTHOR = "Shah Sultan Academy"

# Build settings
BUILD_DIR = "dist"
WORK_DIR = "build"

# PostgreSQL client libraries path (auto-detect common Windows install)
# Default (fallback) path
_DEFAULT_PG_HOME = r"C:\Program Files\PostgreSQL\14"
_PG_BASE = r"C:\Program Files\PostgreSQL"
if os.path.isdir(_PG_BASE):
    try:
        # pick the highest numeric version installed (e.g., 18, 17)
        dirs = [d for d in os.listdir(_PG_BASE) if os.path.isdir(os.path.join(_PG_BASE, d))]
        numeric = [d for d in dirs if d.isdigit()]
        if numeric:
            latest = sorted(numeric, key=lambda x: int(x))[-1]
            PG_HOME = os.path.join(_PG_BASE, latest)
        else:
            PG_HOME = _DEFAULT_PG_HOME
    except Exception:
        PG_HOME = _DEFAULT_PG_HOME
else:
    PG_HOME = _DEFAULT_PG_HOME

PG_LIB_DIR = PG_HOME + r"\lib"
PG_BIN_DIR = PG_HOME + r"\bin"

# Required Python packages
REQUIRED_PACKAGES = [
    'sqlalchemy>=2.0.0',
    'psycopg2-binary>=2.9.0',
    'PyQt5>=5.15.0',
    'pytest>=7.0.0',
    'python-dotenv>=0.19.0'
]

# Hidden imports needed by PyInstaller
HIDDEN_IMPORTS = [
    'sqlalchemy.sql.default_comparator',
    'sqlalchemy.ext.baked',
    'psycopg2',
    'PyQt5.sip',
    'numpy.random',
    'dotenv'
]

# Binary dependencies (DLLs)
_bin_libpq = os.path.join(PG_BIN_DIR, 'libpq.dll')
_crypto_candidates = ['libcrypto-1_1-x64.dll', 'libcrypto-3-x64.dll', 'libcrypto-3.dll']
_ssl_candidates = ['libssl-1_1-x64.dll', 'libssl-3-x64.dll', 'libssl-3.dll']

BINARIES = []
if os.path.exists(_bin_libpq):
    BINARIES.append((_bin_libpq, '.'))

for c in _crypto_candidates:
    p = os.path.join(PG_BIN_DIR, c)
    if os.path.exists(p):
        BINARIES.append((p, '.'))
        break

for s in _ssl_candidates:
    p = os.path.join(PG_BIN_DIR, s)
    if os.path.exists(p):
        BINARIES.append((p, '.'))
        break

# Data files to include
DATAS = []
if os.path.exists('config.json'):
    DATAS.append(('config.json', '.'))
if os.path.isdir('assets'):
    DATAS.append(('assets/*', 'assets'))
if os.path.isdir(os.path.join('tests', 'sample_data')):
    DATAS.append(('tests/sample_data/*', 'tests/sample_data'))

# Environment variables to set in built application
ENV_VARS = {
    'PYTHONPATH': '.',
    'PATH': f"{PG_BIN_DIR};%PATH%"
}