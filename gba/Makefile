TARGET := MinPoke
BUILD := build
LIBBUTANO ?= ../.work/butano/butano
PYTHON ?= python3
SOURCES := src
INCLUDES := include generated
AUDIOBACKEND := null
DMGAUDIOBACKEND := null
ROMTITLE := MINPOKE
ROMCODE := MNPK
USERCXXFLAGS := -Wall -Wextra -fno-tree-loop-distribute-patterns
ifndef LIBBUTANOABS
export LIBBUTANOABS := $(realpath $(LIBBUTANO))
endif
include $(LIBBUTANOABS)/butano.mak
