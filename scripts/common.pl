##
# Locations
##

BEGIN {
push(@INC,"/global/vendor/apache/demo/scripts/");
}


#### Include all required libraries

require '/global/vendor/apache/demo/scripts/spool.pl' || die ("Could not open spool.pl");
require '/global/vendor/apache/demo/scripts/utils.pl' || die ("Could not open utils.pl");
require '/global/vendor/apache/demo/scripts/hl7.pl' || die ("Could not open hl7.pl");

####


$GWHOME="/home1/users/oacis/model/gateway";

$HL7_DATASOURCE=$GWHOME."/data/SaveBB/cma_orders.bb";

$SAMPLEDATA_HOME="/global/vendor/apache/sampledata";

$SAMPLE_PROJECT="mcgill";

$TEMPLATE_DIR = "$SAMPLEDATA_HOME/$SAMPLE_PROJECT/templates";

$RESULT_DIR   = $GWHOME."/data";

$RELOAD_STATUS_FILE="/tmp/envcontrol.status";
$RELOAD_LOG_FILE="/global/vendor/apache/demo/log/reload.log";

##
# Commands 
##

$AT = "/usr/bin/at";

$CP = "/usr/bin/cp";

$LS='/bin/ls ';

$runGwProc="/global/vendor/apache/demo/scripts/runGwProc ";
$RELOAD_DEMO="/global/vendor/apache/demo/scripts/reloadDemo.sh ";

$REFRESH_DATA="/global/vendor/apache/demo/scripts/oaRefreshDtm ";


$INIT="/usr/sbin/init ";

###################### Verifications ###############

if( $ENV{SPOOL_HOME} ) {
  $SPOOL_HOME=$ENV{SPOOL_HOME};
} else { 
  $SPOOL_HOME="/tmp/spool";
}

-d $SPOOL_HOME || die("No Spool Directory Found ($SPOOL_HOME)\n");

$GW_SPOOL="$SPOOL_HOME/gwmodel.oacis";
$ROOT_SPOOL="$SPOOL_HOME/root.other";
$APPSRV_SPOOL="$SPOOL_HOME/appsrv.oacis";

return 1;
