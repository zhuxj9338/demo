##
# Locations
##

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

return 1;
