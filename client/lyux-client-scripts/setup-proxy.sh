#!/bin/bash
set -e
echo 'Acquire::http::Proxy "http://192.168.10.1:3142";' > /etc/apt/apt.conf.d/01proxy
echo "Proxy configured successfully."
