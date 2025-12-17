#!/usr/bin/perl

########################################################################
# Load all the common settings and command definitions that will be used in this script.
#

require '/global/vendor/apache/demo/scripts/common.pl' 
        || die ("Could not open common.pl");

########################################################################

use HL7Factory;
use HL7Msg;
use HL7Seg;

HL7Factory->debug($DEBUG);
HL7Msg->debug($DEBUG);
HL7Seg->debug($DEBUG);

%HL7_WANT  = (
		"ORC.2"		, "ORC2",
                "ORC.4"		, "ORC4",
                "ORC.8"		, "ORC8",
                "OBR.2.1"	, "PlacerNum",
                "OBR.2.2"	, "PlacerAppID",
                "OBR.3.1"	, "FillerNum",
                "OBR.3.2"	, "FillerAppID",
                "OBR.5.1"	, "ExamID",
                "OBR.5.2"	, "ExamAppID"	);


 local($tr_num,$data);

 HL7Factory->loadBBFile($ORDERS_FILE);

 $tr_num = HL7Msg->InstanceCount();

 #print "Loaded [$tr_num] Transactions\n";

 for( $i = 0; $i < $tr_num ; $i++ ) {

	$tr = HL7Factory->getHL7Msg($i);
	print $tr->data();
	#print "TR REF=". ref($tr) ." - DATA($tr)\n";

	#print "DATA(" . join("\n", @{$tr->segments()}) . ")\n";
	#$segs_ref = $tr->segments();
	#print " SEG [1] " . $segs_ref->[1] . "\n";

	#$tr->getDetails("OBR.2.1");

	#for( $s = 0; $s < $tr->getSegmentCount(); $s++ ) {
	#	$seg = $tr->getSegment($s);
	#	print "\tTR REF=". ref($seg) ." - DATA($seg)\n";
	#	for( $f=0; $f < $seg->getFieldCount(); $f++ ) {
	#		print "\t\tFIELD[".$seg->getField($f)."]\n";
	#	}
	#}

 } #EndForEach

 undef $msg_body;
