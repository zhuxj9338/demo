#!/bin/ksh
#
# This script needs to be run as root
#
# Shut down the gateway, Catalina and the database, then
# start the database and reload the modelOdr and modelQueues databases
# from dump files. Finally restart the gateway and Catalina.
#

#
# Parameters:
#	$1	file name for status file
#
#
# required environment variables:
#
# SYBASE_DUMPS	directory where the dumps (demoOdr and demoQueues) are stored
# SA_PWD	password for sa database user

# ODR_DATADEV	device name for modelOdr data
# ODR_LOGDEV	device name for modelOdr log
# ODRSIZE	size of modelOdr
# ODRLOGSIZE	size of modelOdr log
#
# Q_DATADEV	device name for modelQueues data
# Q_LOGDEV	device name for modelQueues log
# QUEUESIZE	size of modelQueues
# QUEUELOGSIZE	size of modelQueues log
#

. /global/vendor/apache/demo/demo.profile


STATUS_FILE=$1
if [ -z "$STATUS_FILE" ]
then
	export STATUS_FILE=$DEMO_HOME/log/reload_status
fi

if [ ! -d $DEMO_HOME/log ]
then
	su - appsrv -c "mkdir $DEMO_HOME/log"
fi

LOG_FILE=$DEMO_HOME/log/reload.log

BB_FILES="cma_orders.bb cma_observ?.bb cma_adt.bb"


# Start the gateway
function startGateway {
	setStatus "WAITING For Gateway Startup"
	su - gwmodel -c "gwStart"
#	su - gwmodel -c "ipc.clean"
#	su - gwmodel -c "ProcCtl STARTUP" 
}

# Stop the gateway
function stopGateway {
	setStatus "WAITING For Gateway Shutdown"
	su - gwmodel -c "ipcDriver ProcCtl SHUTDOWN" 
}

# Start Catalina
function startCatalina {
	$DEMO_HOME/scripts/catalina start
}

# Stop Catalina
function stopCatalina {
	$DEMO_HOME/scripts/catalina stop
}

function startJabber {
	$DEMO_HOME/scripts/jabber start
}

function stopJabber {
	$DEMO_HOME/scripts/jabber stop
}

# RefreshData the gateway
function refreshData {
	su - gwmodel -c " $DEMO_HOME/scripts/oaRefreshDtm " 
}

# Start Sybase
function startSybase {
	/etc/init.d/oacis_sybase start
	/bin/true
	while [ $? == 0 ]
	do
		setStatus "WAITING For Sybase Startup"
		sleep 5
		echo "Trying to connect to database"
		doSaCommand "login attempt" "use modelOdr\ngo\nselect getdate()" | /usr/xpg4/bin/grep -Eq -e 'CT-LIBRARY error' -e 'please wait and try again'
	done
	echo "Connected to database"
}

# Stop Sybase
function stopSybase {
	/etc/init.d/oacis_sybase stop
}

# Execute a database command as 'sa' on the master db
function doSaCommand {
	echo "$1"
	echo "$2"
	echo "use master\ngo\n$2\ngo\n" | isql -U sa -P $SA_PWD
}

# Reload Odr
function reloadOdr {
 DBNAME=modelOdr
 doSaCommand "Dropping $DBNAME" \
	"drop database $DBNAME"
 doSaCommand "Creating new $DBNAME" \
	"create database $DBNAME on $ODR_DATADEV=$ODRSIZE log on $ODR_LOGDEV=$ODRLOGSIZE for load"
 doSaCommand "Loading data into $DBNAME" \
	"load database $DBNAME from '$SYBASE_DUMPS/demoOdr'"
 doSaCommand "Bring $DBNAME online" \
	"online database $DBNAME"
# doSaCommand "Add required Aliases" \
# 	"sp_addalias dblmodel,dbo"
 doSaCommand "Set automatic log truncation" \
 	"EXEC sp_dboption '$DBNAME','trunc log on chkpt',true\ngo\nuse $DBNAME\ngo\ncheckpoint"
}

# Reload Queues
function reloadQueues {
 DBNAME=modelQueues
 doSaCommand "Dropping $DBNAME" \
	"drop database $DBNAME"
 doSaCommand "Creating new $DBNAME" \
	"create database $DBNAME on $Q_DATADEV=$QUEUESIZE log on $Q_LOGDEV=$QUEUELOGSIZE for load"
 doSaCommand "Loading data into $DBNAME" \
	"load database $DBNAME from '$SYBASE_DUMPS/demoQueues'"
 doSaCommand "Bring $DBNAME online" \
	"online database $DBNAME"
# doSaCommand "Add required Aliases" \
# 	"sp_addalias dblqmgr,dbo"
 doSaCommand "Set automatic log truncation" \
 	"EXEC sp_dboption '$DBNAME','trunc log on chkpt',true\ngo\nuse $DBNAME\ngo\ncheckpoint"
}

# Remove sequence numbers for queues
function removeQueuesSequences {
	rm gwmodel/data/seqNumbers/*
}

# Remove BB files
function removeBBFiles {
	# $1: the file to be removed
	if [ ! -z "$1" ]
	then
		rm ~gwmodel/data/SaveBB/$1
	fi
}

# Set status
function setStatus {
	echo "$1 `date`"
	echo "$1 `date`" > $STATUS_FILE
}

function reloadDemo {

	# Step 1: Stop gateway
	setStatus "STOPPING Gateway"
	stopGateway

	# Step 2: Stop catalina
	setStatus "STOPPING Catalina"
	stopCatalina

	# Step 2.1: Stop catalina
	setStatus "STOPPING Jabber"
	stopJabber


	
	# Step 3: restart Sybase
	setStatus "STOPPING Sybase"
	stopSybase
	setStatus "STARTING Sybase"
	startSybase
	
	# Step 4: reload Odr
	setStatus "RELOADING Odr"
	reloadOdr
	
	# Step 5: reload Queues database
	setStatus "RELOADING Queues"
	reloadQueues

	# Step 6: remove Queues/gateway sequences
	setStatus "DELETING Sequences"
	removeQueuesSequences

	# Step 7: remove bb files from gateway
	setStatus "DELETING BB Files"
	if [ ! -z "$BB_FILES" ]
	then
		for i in "$BB_FILES"
		do
			removeBBFiles $i
		done 
	fi
	
	setStatus "REFRESHING DATA"
	refreshData


	# Step8: restart Gateway
	setStatus "STARTING Gateway"
	startGateway
	
	# Step 9: restart Jabber
	setStatus "STARTING Jabber"
	startJabber

	# Step 9.1: restart Catalina
	setStatus "STARTING Catalina"
	startCatalina
	
	# Step 10: Done
	setStatus "STARTED Demo"

}

# Sanity checks:
if [ "$USER" != "root" ]
then
	echo "Must be root to run reloadDemo.sh"
	exit
fi

if [ ! -d $DEMO_HOME/log ]
then
	echo "Must have a log directory under $DEMO_HOME"
	exit
fi

# run everything
reloadDemo > $LOG_FILE 2>&1

sleep 5

if [ -f $STATUS_FILE ]; then
   rm $STATUS_FILE
fi

