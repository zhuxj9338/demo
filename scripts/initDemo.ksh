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


	;;
	stop)
		echo "Stopping Spools"
		for spoolName in $SPOOLS; do
		        stopSpool $spoolName
		done
	;;
	*)
		echo "$0 [ start | stop ]"
	;;
esac

if [ -f /export/home/oacis/builder/demo/scripts/named ]; then
 /export/home/oacis/builder/demo/scripts/named $1
fi

if [ -f /export/home/oacis/builder/demo/scripts/apache ]; then
 /export/home/oacis/builder/demo/scripts/apache $1
fi

exit 0
