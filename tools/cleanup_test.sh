#!/bin/bash
cd ~/tos7test/$1 && docker compose -p $1 down -v >/dev/null 2>&1; docker run --rm -v $HOME/tos7test:/x alpine:3.20 rm -rf /x/$1; echo cleaned $1
