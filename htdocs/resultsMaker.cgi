#!/usr/bin/perl

require 'cgi-lib.pl' || die ("Could not open cgi-lib.pl");


########################################################################
$GWHOME="/home1/users/oacis/model/gateway";

$ORDERS_FILE=$GWHOME."/data/SaveBB/cma_orders.bb";

$WORK_DIR="/tmp/datamaker";

$TEMPLATE_DIR=$GWHOME."/data/results";

$RESULT_DIR=$GWHOME."/data";

%RESULT_FILES= ("LAB","cma_lab_res_bb.bb",
				"RAD","cma_rad_res_bb.bb");

%RESULT_PROCS= ("LAB","CMA_LAB_RES_BB",
				"RAD","CMA_RAD_RES_BB" );

%RESULT_MAP  = ("CBC","LAB",
				"DPCXR","RAD",
				"DCH1","RAD",
				"*","LAB");   # Make a default entry


#if( ! -d $WORK_DIR ) {
#	mkdir $WORK_DIR;
#}


$LS='/bin/ls ';

$runGwProc="/global/vendor/apache/demo/scripts/runGwProc ";


########################################################################

&ReadParse();
print &PrintHeader();

$event=$in{event};

if( $ENV{REQUEST_METHOD} eq "GET" ) {
	if( ! $event) { &print_makeresult(); }
	elsif( $event eq "makeresult" ) { &respond_makeresult();	}

} elsif( $ENV{REQUEST_METHOD} eq "POST" ) {

} #EndPost

exit(0);


#################              #############################

sub make_result_list() {

opendir(tmplt,"$TEMPLATE_DIR") || die("Could not open dir ($!): $TEMPLATE_DIR");

 while($entry = readdir tmplt) {
	$filename = $TEMPLATE_DIR."/".$entry;
	if( -f $filename ) {
		$result_count++;
		$OPTION="";
		$OPTION=" SELECTED " if ($result_count==1);
		$RESULTS_OPTIONS .= "<OPTION $OPTION>$entry\n";

		$RESULTS{$entry}++;
	}
 }

closedir(tmplt);

} #EndSub


sub make_order_list() {

open(orders,"<$ORDERS_FILE") || die("Could not open file ($!): $ORDERS_FILE");
while(<orders>) {
	if( /OBR/ ) {
		$order_count++;

		local(@OBR_DETAILS) = split(/\|/,$_);
		local(@id)=split(/\^/,@OBR_DETAILS[2]);
		local($ID)=@id[0];
		local(@exam_type)=split(/\^/,@OBR_DETAILS[4]);
		local($TYPE)=@exam_type[0];

		# Count uniq orders
		$TYPE_NUM{$TYPE}++;

		$ORDERS{$ID}=$TYPE;

		$OPTION="";
		$OPTION=" SELECTED " if( $order_count == 1 );

		$ORDERS_OPTIONS .= "<OPTION VALUE=\"$ID\" $OPTION>$order_count - $TYPE [$TYPE_NUM{$TYPE} ]\n";
	}
} #EndWhile

close(orders);

} #End

sub print_makeresult() {

&make_order_list();
&make_result_list();

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
<TABLE BORDER=1>
<FORM ACTION="$ENV{SCRIPT_NAME}"  METHOD=GET NAME="makeresult">
<TR><TH COLSPAN=2><INPUT TYPE=SUBMIT VALUE="Make Result"></TH></TR>
<TR><TH>Placed Orders</TH><TH>Available Results</TH></TR>
<TR>


<TD>
<SELECT NAME="ORDER" SIZE=10>
$ORDERS_OPTIONS
</SELECT>
</TD>

<TD>
<SELECT NAME="RESULT" SIZE=10>
$RESULTS_OPTIONS
</SELECT>
</TD>
</TR>
<INPUT TYPE="HIDDEN" NAME="event" value="makeresult">
</FORM>
</TABLE>
<BODY>
</HTML>
EOH



} #End Sub


sub respond_makeresult() {

&make_order_list();
&make_result_list();

$order=$in{ORDER};
$result=$in{RESULT};

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
<H4>Placing order for $order ( $ORDERS{$order} ) Resulting as ($result) </H4>
<PRE>
EOH

if( $ORDERS{$order} && $RESULTS{$result} ) {

# Determine filename to read result
$FILENAME=$TEMPLATE_DIR."/".$result;

# Read in the result file
$content = `cat $FILENAME`;

# Prepare data
$DATE=`date +'%Y%m%d%H%M%S'`;
chomp($DATE);

# Put data in hashtable to be used for replacements
$CONTEXT{DATE}=$DATE;
$CONTEXT{ORDER}=$order;

# Process all replacements
foreach $element (keys %CONTEXT) {
	$content =~ s/\$$element/$CONTEXT{$element}/g;
}

# Content now is ready for output

$ORDER_TYPE=$ORDERS{$order};

#foreach $e (keys %RESULT_MAP) {
#	print "$e -- $RESULT_MAP{$e}\n";
#}

$ORDER_CATEGORY=$RESULT_MAP{$ORDER_TYPE};

if( ! $RESULT_MAP{$ORDER_TYPE} ) { 
  $ORDER_CATEGORY=$RESULT_MAP{"*"}; #Take the default
}

$outputfilename = $RESULT_DIR."/".$RESULT_FILES{$ORDER_CATEGORY};
print "Writing $ORDER_TYPE ($ORDER_CATEGORY) Result to $outputfilename\n";

open(output,"> $outputfilename") || die("Could not open file ($!): $outputfilename");
print output $content;
close(output);


if( ! &execute("$runGwProc $RESULT_PROCS{$ORDER_CATEGORY}") ) {
	print "Started Process  $RESULT_PROCS{$ORDER_CATEGORY}";
} else {
	print "Something wrong? ($error_code):\n$result\n";
}

} else {
	print "<FONT COLOR=red>Error: Unavailable Order ($order) or result ($result)</FONT>\n";
}
	
print <<EOH;
</PRE>
<BODY>
</HTML>
EOH

} #End Sub

##
# Will Execute a command, return 0 for Success, any other value for error
# $result will contain the standard output and error of the executed command
# $error_code will hold the error_code (0: Success, xxxx: for an error ...)
##
sub execute {
 local($CMD) = shift(@_);
 $result = `$CMD @_ 2>&1`;
 if ( $? ) { $error_code = $? >> 8; return $error_code; }
 else {  return 0; }
} #EndSub Execute

