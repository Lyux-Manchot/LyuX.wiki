#!/bin/bash
for u in lucas.martin emma.bernard hugo.dubois thomas.durand sophie.leroy; do
    echo "=== Testing $u ==="
    su - "$u" -c 'pwd; whoami; id; ls -d Bureau Documents'
done
