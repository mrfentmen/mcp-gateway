#!/usr/bin/env python3
"""Start the gateway in a new session so it survives terminal/tool cleanup."""
import os
import sys

if os.fork() > 0:
    sys.exit(0)
os.setsid()
if os.fork() > 0:
    sys.exit(0)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.execv("/bin/bash", ["/bin/bash", "./start-gateway.sh"])
