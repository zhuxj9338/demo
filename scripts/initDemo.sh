#!/bin/sh

DEMO_INIT=/global/vendor/apache/demo/scripts/initDemo.ksh

case "$1" in
        start)
                echo "$DEMO_INIT $1" | su - root
        ;;
        stop)
                echo "$DEMO_INIT $1" | su - root
        ;;
        *)
                echo "$0 [ start | stop ]"
        ;;
esac

exit 0
