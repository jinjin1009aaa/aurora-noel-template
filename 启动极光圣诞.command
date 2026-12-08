#!/bin/bash
cd "$(dirname "$0")" || exit 1
python3 start.py
status=$?
if [ "$status" -ne 0 ]; then
  read -r -p '启动失败。按回车关闭。'
fi
exit "$status"
