##
# All these settings are required for the demo control environment
##

## Unless otherwise stated all settings are REQUIRED

SPOOL_HOME='/tmp/spool'; export SPOOL_HOME

SPOOLS="gwmodel.oacis root.other appsrv.oacis"; export SPOOLS

DEMO_HOME=/global/vendor/apache/demo; export DEMO_HOME

. /global/vendor/apache/demo/scripts/functions

PATH=$PATH:$DEMO_HOME/scripts

## WHERE ARE THE SYBASE DATABASE DUMPS? of demoOdr and demoQueues
SYBASE_DUMPS=/sybdmp; export SYBASE_DUMPS

## The SYBASE SA PASSWORD
SA_PWD=chathatsa; export SA_PWD

# ODR_DATADEV   device name for modelOdr data
# ODR_LOGDEV    device name for modelOdr log
# ODRSIZE       size of modelOdr
# ODRLOGSIZE    size of modelOdr log
#
# Q_DATADEV     device name for modelQueues data
# Q_LOGDEV      device name for modelQueues log
# QUEUESIZE     size of modelQueues
# QUEUELOGSIZE  size of modelQueues log

ODR_DATADEV='sybdata1'; export ODR_DATADEV
ODR_LOGDEV='syblog1'; export ODR_LOGDEV
ODRSIZE=280; export ODRSIZE
ODRLOGSIZE=60; export ODRLOGSIZE

Q_DATADEV='sybdata1'; export Q_DATADEV
Q_LOGDEV='syblog1'; export Q_LOGDEV
QUEUESIZE=20; export QUEUESIZE
QUEUELOGSIZE=10; export QUEUELOGSIZE


