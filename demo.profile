##
# All these settings are required for the demo control environment
##

## Unless otherwise stated all settings are REQUIRED

SPOOL_HOME='/tmp/spool'; export SPOOL_HOME

SPOOLS="gwmodel.oacis root.other"; export SPOOLS

DEMO_HOME=/global/vendor/apache/demo; export DEMO_HOME

. /global/vendor/apache/demo/scripts/functions

PATH=$PATH:$DEMO_HOME/scripts

SYBASE_DUMPS=/sybdmp; export SYBASE_DUMPS

#SA_PWD=demosa; export SA_PWD
SA_PWD=chathatsa; export SA_PWD

DATADEV='sybdata1'; export DATADEV
LOGDEV='syblog1'; export LOGDEV

ODRSIZE=280; export ODRSIZE
ODRLOGSIZE=60; export ODRLOGSIZE
QUEUESIZE=20; export QUEUESIZE
QUEUELOGSIZE=10; export QUEUELOGSIZE

