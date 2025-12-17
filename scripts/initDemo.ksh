#!/bin/ksh

DEMO_PROFILE=/global/vendor/apache/demo/demo.profile

if [ -f $DEMO_PROFILE ]; then
   . $DEMO_PROFILE
else
   echo "Failed to initiate Demo Control Environment: missing file $DEMO_PROFILE"
   exit 1
fi

case "$1" in
	start)
		echo "Starting Spools"
		for spoolName in $SPOOLS; do
		        makeSpool $spoolName
		done

                if [ -f /usr/local/named/sbin/named ]; then
                  /usr/local/named/sbin/named
                fi


	;;
	stop)
		echo "Stopping Spools"
		for spoolName in $SPOOLS; do
		        stopSpool $spoolName
		done

                if [ -f /usr/local/named/etc/named.pid ]; then
                  kill -TERM `cat /usr/local/named/etc/named.pid`
                fi

	;;
	*)
		echo "$0 [ start | stop ]"
	;;
esac

if [ -f /global/vendor/apache/demo/scripts/apache ]; then
 /global/vendor/apache/demo/scripts/apache $1
fi

exit 0
