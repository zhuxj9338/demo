#!/usr/bin/perl

BEGIN {
push(@INC,"/global/vendor/apache/demo/scripts/");
}

require 'cgi-lib.pl' || die ("Could not open cgi-lib.pl");

########################################################################
# Load all the common settings and command definitions that will be used in this script.
#

require '/global/vendor/apache/demo/scripts/common.pl' 
        || die ("Could not open common.pl");

########################################################################

## 
# Read the contents of the current request and parse it.
##
&ReadParse();

## 
# Print the standard response header (Content-Type: text/html\n\n)
##
print &PrintHeader();

## 
# Get the EVENT from the URL is any is available.
##
$EVENT=$in{EVENT};

##
# Currenlty we only deal with GET requests
##
if( $ENV{REQUEST_METHOD} eq "GET" ) {

	# If there is no EVENT, this is must be the first submission to this script.
	# Print the main page
	if( ! $EVENT) { &print_makeresult(); }

	# Else: Check what the requested EVENT is and process it accordingly
	elsif( $EVENT eq "makeresult" ) { &respond_makeresult();	}

} elsif( $ENV{REQUEST_METHOD} eq "POST" ) {
	&usage();	
} else {
	&usage();	
}

exit(0);


#################              #############################

sub usage {

print <<EOH;
<HTML>
<HEADER>
</HEADER>
<BODY BGCOLOR=WHITE>
<FONT COLOR=RED SIZE=+2>
This method ($ENV{REQUEST_METHOD}) of interaction with this script is not in use.
</FONT>
</BODY>
</HTML>
EOH

} #EndSub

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

 $tr_num = &loadBB($ORDERS_FILE);

 for( $i = 0; $i < $tr_num ; $i++ ) {
        local $msg = @msg_list[$i];
        &mine_data($msg);
 } #EndForEach

 # print "Created " . DataHolder->getInstanceCount() ."\n";

 @all = @{ DataHolder->getAll() };

 # print "Num = ".scalar(@all)."\n";

 for $dh (@all) {

        #for( $sk=0; $sk < scalar(@HL7_TR_GLOBAL); $sk++) {
        #print @HL7_TR_GLOBAL[$sk]."=".$dh->get(@HL7_TR_GLOBAL[$sk])."\n";
        #}

        #print "SubKeys:\n";
        #for( $sk=0; $sk < scalar(@HL7_TR_SUB_KEYS); $sk++) {
        #print @HL7_TR_SUB_KEYS[$sk]."=".$dh->get(@HL7_TR_SUB_KEYS[$sk])."\n";
        #}

	$KEY=$dh->get("OBR.2.1");
	$DISPLAY=$dh->get("PID.5.1")." ".$dh->get("PID.5.2");

	$order_count++;
	$OPTION="";
	$OPTION=" SELECTED " if( $order_count == 1 );
	$ORDERS_OPTIONS .= "<OPTION VALUE=\"$KEY\" $OPTION>$order_count - $DISPLAY\n";

 }


} #End

sub old_make_order_list() {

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
<INPUT TYPE="HIDDEN" NAME="EVENT" value="makeresult">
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
<CENTRE>
<TABLE WIDTH=100% BORDER=1>
<TR>
<TH COLSPAN=2>
<H4>Order (<i>$order</i>) of type (<i>$ORDERS{$order}</i>) Template (<i>$result</i>)</H4>
</TH></TR>
EOH

if( $ORDERS{$order} && $RESULTS{$result} ) {

# Detemine result type 
$ORDER_TYPE=$ORDERS{$order};
$ORDER_CATEGORY=$RESULT_MAP{$ORDER_TYPE};

if( ! $RESULT_MAP{$ORDER_TYPE} ) { 
  $ORDER_CATEGORY=$RESULT_MAP{"*"}; #Take the default
}

# Determine template filename to read result from.
$FILENAME=$TEMPLATE_DIR."/".$result;

# Read in the template result file
$content = `cat $FILENAME`;

# Prepare data
$DATE=`date +'%Y%m%d%H%M%S'`;
chomp($DATE);

# Put data in hashtable to be used for replacements
$CONTEXT{DATE}=$DATE;
$CONTEXT{ORDER}=$order;

print <<EOH;
<TR BGCOLOR=CYAN><TH COLSPAN=2><H5>$ORDER_CATEGORY</H5</TH></TR>
<TR><TH>PROCESS</TH><TD>$RESULT_PROCS{$ORDER_CATEGORY}</TD></TR>
<TR><TH>FILE</TH><TD>$RESULT_FILES{$ORDER_CATEGORY}</TD></TR>

<TR BGCOLOR=CYAN><TH COLSPAN=2><H4>Data</H4></TH></TR>
EOH

# Process all replacements
foreach $element (keys %CONTEXT) {
	$content =~ s/\$$element/$CONTEXT{$element}/g;
	print "<TR><TH ALIGN=LEFT>$element</TH><TD>$CONTEXT{$element}</TD></TR>\n";
}

$next = &getNextSpoolNum($GW_SPOOL);

print <<EOH;
<TR BGCOLOR=CYAN><TH COLSPAN=2><H4>Resulting Transaction:</H4></TH></TR>
<TR><TD COLSPAN=2 ALIGN=LEFT><PRE>$content</PRE></TD></TR>
EOH

# Content now is ready for output
$outputfilename = "$GW_SPOOL/$next.$RESULT_FILES{$ORDER_CATEGORY}";
$copycmd="$CP $outputfilename $RESULT_DIR/$RESULT_FILES{$ORDER_CATEGORY}";
$runcmd ="$runGwProc $RESULT_PROCS{$ORDER_CATEGORY}";

$request = "$copycmd\n$runcmd\n";

&pushSpoolRequest($GW_SPOOL,$next,$request);

if( $ERRORSTR ) {
print <<EOH;
<TR BGCOLOR=RED><TH COLSPAN=2><H4>Failed to Schedule Request - $next</H4></TH></TR>
<TR><TD COLSPAN=2 ALIGN=LEFT><PRE>$ERRORSTR</PRE></TD></TR>
EOH
} else {
print <<EOH;
<TR BGCOLOR=CYAN><TH COLSPAN=2><H4>Schedule Request - $next</H4></TH></TR>
<TR><TD COLSPAN=2 ALIGN=LEFT><PRE>SPOOL($GW_SPOOL)<HR WIDTH=70%>REQUEST:\n$request</PRE></TD></TR>
EOH
}

# Result to $outputfilename\n";

# open(output,"> $outputfilename") || die("Could not open file ($!): $outputfilename");
# print output $content;
# close(output);
#if( ! &execute("$runGwProc $RESULT_PROCS{$ORDER_CATEGORY}") ) {
#	print "Started Process  $RESULT_PROCS{$ORDER_CATEGORY}";
#} else {
#	print "Something wrong? ($error_code):\n$result\n";
#}

} else {
	print "<TR><TH><FONT COLOR=red>Error: Unavailable Order ($order) or result ($result)</FONT></TH></TR>";
}
	
print <<EOH;
</TABLE>
</CENTRE>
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


sub test {

} #EndSub

