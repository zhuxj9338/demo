#!/usr/bin/perl

use DataHolder;

$HL7_TR_MASTER_KEY  = "MSH.6";

@HL7_TR_SUB_KEYS  = (
		"ORC.2"	,
                "ORC.4",
                "ORC.8",
                "OBR.2.1",
                "OBR.2.2",
                "OBR.3.1",
                "OBR.3.2",
                "OBR.5.1",
                "OBR.5.2"
		);

@HL7_TR_GLOBAL = (
		"MSH.6",
		"PID.3",
                "PID.5.1",
                "PID.5.2",
                "PID.7"
               );

%HL7_MAPPING  = (
		"PID.3"		, "Patient ",
                "PID.5"		, "Patient ?",
		"ORC.2"		, "ORC2",
                "ORC.4"		, "ORC4",
                "ORC.8"		, "ORC8",
                "OBR.2.1"	, "PlacerNum",
                "OBR.2.2"	, "PlacerAppID",
                "OBR.3.1"	, "FillerNum",
                "OBR.3.2"	, "FillerAppID",
                "OBR.5.1"	, "ExamID",
                "OBR.5.2"	, "ExamAppID"
		);



################### HL7 Access Methods ##################


sub mine_data {

 local($msg) = @_;

 local(@data);
 local($sk);
 local(%global_tr_data);


 # 1. Get the Transaction Key
 @data = &matchHL7Msg($HL7_TR_MASTER_KEY,$msg);

 die("More than 1 Key ($HL7_TR_MASTER_KEY) in Transaction?") if( scalar(@data) > 1 );

 die("No Master Key? ($HL7_TR_MASTER_KEY)") if( ! @data[0] );

 $global_tr_data = {};

 # 2. Get all the global data
 for( $sk=0; $sk < scalar(@HL7_TR_GLOBAL); $sk++) {

	@data = &matchHL7Msg(@HL7_TR_GLOBAL[$sk],$msg);
 	die("No more that 1 Value expected for @HL7_TR_GLOBAL[$sk]") if( scalar(@data) > 1 );
	if( @data[0] ) {
	   $global_tr_data{@HL7_TR_GLOBAL[$sk]}=@data[0];
	}

 }

# foreach $k (keys %global_tr_data) {
# 	print "Global Key [$k] = $global_tr_data{$k}\n";
# }


# print "SubKeys: ".scalar(@HL7_TR_SUB_KEYS)."\n";

 local(@MSG);
 @MSG = split(/\r/,$msg);

 local($current,$currentseg,$dh);

 for( $seg=0; $seg < scalar(@MSG); $seg++) {

	$currentseg=@MSG[$seg];

 	for( $sk=0; $sk < scalar(@HL7_TR_SUB_KEYS); $sk++) {

		$subkey=@HL7_TR_SUB_KEYS[$sk];

		$current = &matchHL7Seg($subkey, $currentseg );

		if( $current ) {

			# print "Found Data for [$subkey] in ".substr($currentseg,0,3)."\n";
			if( $subkey eq @HL7_TR_SUB_KEYS[0] ) {
				$dh = DataHolder->new(\%global_tr_data) 

			}
			$dh->save($subkey,$current) if( length($current) >= 1 );
		}

 	} #End Inner
 } #End Outter

} #EndSub


##
# Given a HL7 segment and field identifiers like "OBR.2" or "OBR.3.1"
# Return that value out of the globaly loaded HL7 Transaction @MSG
##
sub matchHL7Msg {
 local($request,$msg) = @_;

 # Get the reference
 local(@MSG);

 @MSG = split(/\r/,$msg);
  
 local($value,@result);

 local($s);
 for( $s=0;  $s < scalar(@MSG); $s++ ) {
	$value = &matchHL7Seg($request,@MSG[$s]);
	# Only take none zero length values
	push(@result,$value) if( length($value) >= 1 );
 } #EndFor

 # print "Results ".scalar(@result)."\n";

 return @result;

} #EndSub matchHL7Msg


sub matchHL7Seg {

 local($request,$segment) = @_;

 local($want_segment,$want_field,$want_component) = split(/\./,$request);

 # Decrement requested field num, as the array is actual 0 indexed.
 if( $want_component ) {
    $want_component--;
    $is_want_component++;
 }

 # print "($request) WANT COMPONENT: $want_component\n";

 local(@segment_data,$segment_data_count,$segment_name,$value);

 $segment_name = substr($segment,0,3);

 if( $segment_name eq $want_segment ) {

 #print "FOUND SEGMENT [$want_segment]\n";
 $value = $segment;

  if( $want_field ) {
   	@segment_data = split(/\|/,$segment);
	# print "<B>".@MSG[$s]."</B>\n";

	$segment_data_count= scalar(@segment_data);

	# print "SEGMENT FIELDS [$segment_data_count]  WANT FIELD [$want_field]\n";

	next if( $segment_data_count < $want_field );

   	$value = @segment_data[scalar($want_field)];

	# print "[$request] FOUND FIELD[$value]\n";

	 if( $is_want_component && $want_component >= 0 ) {
		local(@components);
		@components = split(/\^/,$value);
		$value  = @components[$want_component];
		# print "[$request] SUB COMPONENT [$value]\n";
	 }

  }

 }

 return $value;

} #EndSub


##
# Given an HL7 Transaction,
# Remove all \n  leading and trainling > <
# Replace \\013 with \r  (As if to be transmitted over a network)
# Store newly formated transaction into global @msg_list
# return the number of transactions in @msg_list
##
sub store_hl7_tr {

my($msg_str) = @_;

$msg_str =~ s/\n\s+//g; #join continuation lines
$msg_str =~ s/\n//g; #
$msg_str =~ s/\r//g; #
$msg_str =~ s/^>//g; # Strip away leading >
$msg_str =~ s/<$//g; # Strip away trailling <

$msg_str =~ s/\\013/\r/g;       #replace CR escape sequences with real CR's

push(@msg_list,$msg_str);

return scalar(@msg_list);

} #EndSub take_messages


##
# Given an HL7 BB file,
# Read each transaction and pass contents to function store_hl7_tr
##
sub loadBB {

local($bbfilename) = @_;
local($total,$msgBuff);

$total=0;

if( -f $bbfilename ) {
	open(BBFILE,"<$bbfilename") || die("Unable to open file ($bbfilename): $!");
	while(<BBFILE>) {
		 if( /^\n/ ) { # Empty Line (Indicates end of message >MSH...<\n
		  $total = &store_hl7_tr($msgBuff);
		  $msgBuff = "";
		 } else { 
			$msgBuff .= $_; # Append to current message buffer
		 }
	} #EndWhile
	close(BBFILE);
	
} #EndIf

 return $total;

} #EndSub


return 1;
