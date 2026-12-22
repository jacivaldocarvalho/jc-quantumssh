#!/bin/bash
set -euo pipefail

exec 3<>/dev/tcp/127.0.0.1/2222
IFS= read -r -t 2 banner <&3
[[ $banner == SSH-2.0-OpenSSH_* ]]
