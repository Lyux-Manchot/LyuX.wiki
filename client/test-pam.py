#!/usr/bin/env python3
import ctypes
import ctypes.util

# Load libpam
libpam = ctypes.CDLL(ctypes.util.find_library("pam"))

PAM_PROMPT_ECHO_OFF = 1
PAM_PROMPT_ECHO_ON = 2
PAM_ERROR_MSG = 3
PAM_TEXT_INFO = 4

class pam_message(ctypes.Structure):
    _fields_ = [("msg_style", ctypes.c_int), ("msg", ctypes.c_char_p)]

class pam_response(ctypes.Structure):
    _fields_ = [("resp", ctypes.c_char_p), ("resp_retcode", ctypes.c_int)]

conv_func = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.POINTER(pam_message)), ctypes.POINTER(ctypes.POINTER(pam_response)), ctypes.c_void_p)

class pam_conv(ctypes.Structure):
    _fields_ = [("conv", conv_func), ("appdata_ptr", ctypes.c_void_p)]

def authenticate(username, password, service="login"):
    libc = ctypes.CDLL(ctypes.util.find_library("c"))

    def py_conv(num_msg, msg, resp, appdata_ptr):
        responses = (pam_response * num_msg)()
        for i in range(num_msg):
            m = msg[i].contents
            if m.msg_style == PAM_PROMPT_ECHO_OFF:
                p_copy = libc.strdup(password.encode('utf-8'))
                responses[i].resp = p_copy
                responses[i].resp_retcode = 0
            else:
                responses[i].resp = None
                responses[i].resp_retcode = 0
        
        # Allocate array of responses
        resp_mem = libc.malloc(ctypes.sizeof(pam_response) * num_msg)
        ctypes.memmove(resp_mem, ctypes.byref(responses), ctypes.sizeof(pam_response) * num_msg)
        resp[0] = ctypes.cast(resp_mem, ctypes.POINTER(pam_response))
        return 0

    c_conv = conv_func(py_conv)
    conv = pam_conv(c_conv, 0)
    pamh = ctypes.c_void_p()

    res = libpam.pam_start(service.encode('utf-8'), username.encode('utf-8'), ctypes.byref(conv), ctypes.byref(pamh))
    if res != 0:
        return False, f"pam_start failed: {res}"

    res = libpam.pam_authenticate(pamh, 0)
    if res != 0:
        libpam.pam_end(pamh, res)
        return False, f"pam_authenticate failed with code: {res}"

    res = libpam.pam_acct_mgmt(pamh, 0)
    libpam.pam_end(pamh, res)
    return res == 0, f"Result: {res}"

if __name__ == "__main__":
    users = ["lucas.martin", "emma.bernard", "hugo.dubois", "thomas.durand", "sophie.leroy"]
    for u in users:
        ok_sddm, msg = authenticate(u, "Lyux2026!", service="sddm")
        print(f"SDDM Auth for {u} / Lyux2026! : {'SUCCESS' if ok_sddm else 'FAILED'} ({msg})")

