#!/usr/bin/perl

################### HL7 Access Methods ##################

##
# Given a HL7 Transaction
# Break it into segments and store into global %MSG
# Return the count of segments in  Transaction
##
sub take_hl7
{
 local($msg) = @_;

 local(@fields,$segname,$segcount);

 $msg =~ s/\n//g;
 $msg =~ s/^>//g;
 $msg =~ s/<$//g;

 @segments = split(/\r/,$msg);
 %MSG = '';

 foreach $seg (@segments) {
   ($segname,@fields) = split(/\|/,$seg);
   $MSG{$segname} = join("|",@fields);
   $segcount++;
  }

 return $segcount; 

} #EndSub take_hl7


##
# Given a HL7 segment and field identifiers like "OBR.2"
# Return that value out of the globaly loaded HL7 Transaction %MSG
##
sub get_hl7 {
 local($request) = @_;
 local($segname,$fnum) = split(/\./,$request);

 # Decrement requested field num, as the array is actual 0 indexed.
 $fnum--;

 # print "REQUEST: $request  , will get $segname:$fnum\n";

 local(@fields);
 $fvalue='';
 if( $MSG{$segname} ) {
   @fields = split(/\|/,$MSG{$segname});
   $fvalue = @fields[$fnum];
 }
 return $fvalue;
} #EndSub get_hl7

##
# Given an HL7 Transaction,
# Remove all \n  leading and trainling > <
# Replace \\013 with \r  (As if to be transmitted over a network)
# Store newly formated transaction into global @msg_list
# return the number of transactions in @msg_list
##
sub store_hl7_tr {

($msg_str) = @_;
$msg_str =~ s/\n\s+//g; #join continuation lines
$msg_str =~ s/\\013/\r/g;       #replace CR escape sequences with CR's

$msg_str =~ s/^>//g; # Strip away leading >
$msg_str =~ s/<$//g; # Strip away trailling <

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

$tr_num = &loadBB(shift(@ARGV));

print "Number of Transactions: $tr_num\n"; 

foreach $msg_body (@msg_list) {
	$SG = &take_hl7($msg_body);
        print "Segment count: $SG\n";

	$REQUEST="ORC.2"; print "$REQUEST=". &get_hl7($REQUEST)."\n";
	$REQUEST="ORC.4"; print "$REQUEST=". &get_hl7($REQUEST)."\n";
	$REQUEST="ORC.8"; print "$REQUEST=". &get_hl7($REQUEST)."\n";
	$REQUEST="OBR.2"; print "$REQUEST=". &get_hl7($REQUEST)."\n";
	$REQUEST="OBR.3"; print "$REQUEST=". &get_hl7($REQUEST)."\n";

}
