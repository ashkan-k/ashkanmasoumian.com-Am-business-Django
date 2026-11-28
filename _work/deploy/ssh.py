"""Thin SSH/SFTP helpers for the deploy (credentials come from the environment)."""

import os
import sys

import paramiko

HOST = os.environ.get("AM_SSH_HOST", "76.13.146.52")
USER = os.environ.get("AM_SSH_USER", "root")
PASSWORD = os.environ.get("AM_SSH_PASSWORD", "")


def connect(timeout=20):
    if not PASSWORD:
        raise SystemExit("AM_SSH_PASSWORD is not set")
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(HOST, port=22, username=USER, password=PASSWORD,
                   timeout=timeout, banner_timeout=timeout, auth_timeout=timeout,
                   look_for_keys=False, allow_agent=False)
    return client


def run(client, command, timeout=120, quiet=False):
    stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
    out = stdout.read().decode("utf-8", "replace")
    err = stderr.read().decode("utf-8", "replace")
    code = stdout.channel.recv_exit_status()
    if not quiet:
        print(f"$ {command}\n{out}{err}")
    return code, out, err


def sftp(client):
    return client.open_sftp()
