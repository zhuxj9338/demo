#!/usr/bin/perl

########################################################################
# Load all the common settings and command definitions that will be used in this script.
#

require '/global/vendor/apache/demo/scripts/common.pl' 
        || die ("Could not open common.pl");

########################################################################

 $tr_num = &loadBB($ORDERS_FILE);

 print "Loaded [$tr_num] Transactions\n";

 for( $i = 0; $i < $tr_num ; $i++ ) {
	local $msg = @msg_list[$i];
	#print "Message ($msg)\n";
	&mine_data($msg);

 } #EndForEach

 print "Created " . DataHolder->getInstanceCount() ."\n";

 @all = @{ DataHolder->getAll() };

 print "Num = ".scalar(@all)."\n";

 for $dh (@all) {
	print "Showing ".ref($dh)." - ".$dh."\n";


	print "Globals:\n";

	for( $sk=0; $sk < scalar(@HL7_TR_GLOBAL); $sk++) {	
		print @HL7_TR_GLOBAL[$sk]."=".$dh->get(@HL7_TR_GLOBAL[$sk])."\n";
	}

	print "SubKeys:\n";
	for( $sk=0; $sk < scalar(@HL7_TR_SUB_KEYS); $sk++) {	
		print @HL7_TR_SUB_KEYS[$sk]."=".$dh->get(@HL7_TR_SUB_KEYS[$sk])."\n";
	}


 }
