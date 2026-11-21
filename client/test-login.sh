#!/bin/bash
echo "Testing su - lucas.martin:"
su - lucas.martin -c 'id; whoami; pwd'
echo "Testing python pam auth:"
python3 -c "
import crypt, spwd
try:
    sp = spwd.getspnam('lucas.martin')
    print('lucas.martin in shadow, hash starts with:', sp.sp_pwdp[:10] if sp.sp_pwdp else 'EMPTY')
    test_hash = crypt.crypt('Lyux2026!', sp.sp_pwdp)
    if test_hash == sp.sp_pwdp:
        print('PASSWORD Lyux2026! MATCHES SHADOW HASH!')
    else:
        print('PASSWORD DOES NOT MATCH HASH!')
except Exception as e:
    print('Error:', e)
"
