#!/bin/bash
# ============================================================
#  LifeLine Hub — One-Command Setup Script
#  Run: bash setup.sh
# ============================================================

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo ""
echo -e "${RED}  ██╗     ██╗███████╗███████╗██╗     ██╗███╗   ██╗███████╗${NC}"
echo -e "${RED}  ██║     ██║██╔════╝██╔════╝██║     ██║████╗  ██║██╔════╝${NC}"
echo -e "${RED}  ██║     ██║█████╗  █████╗  ██║     ██║██╔██╗ ██║█████╗  ${NC}"
echo -e "${RED}  ██║     ██║██╔══╝  ██╔══╝  ██║     ██║██║╚██╗██║██╔══╝  ${NC}"
echo -e "${RED}  ███████╗██║██║     ███████╗███████╗██║██║ ╚████║███████╗${NC}"
echo -e "${RED}  ╚══════╝╚═╝╚═╝     ╚══════╝╚══════╝╚═╝╚═╝  ╚═══╝╚══════╝${NC}"
echo -e "${BLUE}                  LifeLine Hub Setup${NC}"
echo ""

# --- Python check ---
echo -e "${YELLOW}[1/6] Checking Python...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Python3 not found. Install Python 3.10+ first.${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo -e "${GREEN}    Python $PYTHON_VERSION found.${NC}"

# --- Virtual environment ---
echo -e "${YELLOW}[2/6] Creating virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}    Virtual environment created.${NC}"
else
    echo -e "${GREEN}    Virtual environment already exists.${NC}"
fi

# Activate
source venv/bin/activate

# --- Install dependencies ---
echo -e "${YELLOW}[3/6] Installing dependencies...${NC}"
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo -e "${GREEN}    Dependencies installed.${NC}"

# --- Create media dirs ---
echo -e "${YELLOW}[4/6] Creating media directories...${NC}"
mkdir -p media/proofs media/resource_images staticfiles
echo -e "${GREEN}    Directories ready.${NC}"

# --- Database setup ---
echo -e "${YELLOW}[5/6] Running migrations...${NC}"
python manage.py migrate --run-syncdb
echo -e "${GREEN}    Database ready.${NC}"

# --- Superuser ---
echo -e "${YELLOW}[6/6] Creating admin superuser...${NC}"
echo ""
echo -e "${BLUE}  You will create the admin account now.${NC}"
echo -e "${BLUE}  This account will have full access to the Admin Panel.${NC}"
echo ""
python manage.py createsuperuser
echo ""

# --- Load sample data (optional) ---
if [ -f "sample_data.json" ]; then
    echo -e "${YELLOW}Loading sample data...${NC}"
    python manage.py loaddata sample_data.json
    echo -e "${GREEN}    Sample data loaded.${NC}"
fi

# --- Done ---
echo ""
echo -e "${GREEN}============================================================${NC}"
echo -e "${GREEN}  LifeLine Hub is ready!${NC}"
echo -e "${GREEN}============================================================${NC}"
echo ""
echo -e "  Run the server:  ${YELLOW}source venv/bin/activate && python manage.py runserver${NC}"
echo -e "  Open browser:    ${BLUE}http://127.0.0.1:8000/${NC}"
echo -e "  Admin panel:     ${BLUE}http://127.0.0.1:8000/admin-panel/${NC}"
echo -e "  Django admin:    ${BLUE}http://127.0.0.1:8000/admin/${NC}"
echo ""
