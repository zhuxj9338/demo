#!/bin/ksh

. /global/vendor/apache/demo/scripts/functions

SPOOLS="gwmodel.oacis root.other"

case "$1" in
	start)
		echo "Starting Spools"
		for spoolName in $SPOOLS; do
		        makeSpool $spoolName
		done


	;;
	stop)
		echo "Stopping"
	;;
	*)
		echo "$0 [ start | stop ]"
	;;
esac

exit 0
