##
# Locations
##

$GWHOME="/home1/users/oacis/model/gateway";

$ORDERS_FILE=$GWHOME."/data/SaveBB/cma_orders.bb";

$SAMPLEDATA_HOME="/global/vendor/apache/sampledata";

$SAMPLE_PROJECT="mcgill";

$TEMPLATE_DIR = "$SAMPLEDATA_HOME/$SAMPLE_PROJECT/templates";

$RESULT_DIR   = $GWHOME."/data";

%RESULT_FILES= ("LAB","cma_lab_res_bb.bb",
                                "RAD","cma_rad_res_bb.bb");

%RESULT_PROCS= ("LAB","CMA_LAB_RES_BB",
                                "RAD","CMA_RAD_RES_BB" );

%RESULT_MAP  = ("CBC","LAB",
                                "DPCXR","RAD",
                                "DCH1","RAD",
                                "*","LAB");   # Make a default entry


$STATUS_FILE="/tmp/envcontrol.status";


##
# Commands 
##

$AT = "/usr/bin/at";

$CP = "/usr/bin/cp";

$LS='/bin/ls ';

$runGwProc="/global/vendor/apache/demo/scripts/runGwProc ";
$RELOAD_DEMO="/global/vendor/apache/demo/scripts/reloadDemo.sh ";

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


##################### FUNCTIONS ##############

sub getNextSpoolNum() {
	my($WORKDIR) = @_;
	my($filename,$count);
	$count=0;
        opendir(wd,$WORKDIR);
        while( $filename = readdir wd ) {
                if( $filename =~ /^request\./ ) {
			$count++;
                }
        }
        closedir(wd);
	$count++;
	return $count;
}

sub pushSpoolRequest() {

	my($WORKDIR,$NUM,$CONTENT) = @_;
	my($filename);

	if( ! -d $WORKDIR )  {
	    $ERRORSTR="<FONT COLOR=RED>No Spool Directory Found ($WORKDIR)\nPlease Ensure Spools are running (should be started when server is started)</FONT>";
	    return 0;
	}

	$PIDFILE="$WORKDIR/.pid.job_runner";

	if( ! -f $PIDFILE )  {
	    $ERRORSTR="<FONT COLOR=RED>Will not Schedule Job: Job runner is not functioning (Missing pidfile: $PIDFILE)</FONT>";
	    return 0;
	}

	$filename="$WORKDIR/request.$NUM";
        open(RQ,">$filename");
	print RQ $CONTENT;
	close(RQ);
	return 1;

}
