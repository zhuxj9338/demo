#!/usr/bin/perl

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

@DISPLAY_EVENTS= (
		"GATEWAY_START",
		"GATEWAY_STOP", 
		"APPSRV_START", 
		"APPSRV_STOP",
                "REBOOT",
		"HALT",
		"RELOAD",
		"SHOW_RELOAD_STATUS",
		"JABBER_START",
		"JABBER_STOP"
		 );

%VALID_EVENTS= (

		"APPSRV_START","Start the Application Server",
		"CONFIRMED_APPSRV_START","Start the Application Server",

		"APPSRV_STOP","Stop the Application Server",
		"CONFIRMED_APPSRV_STOP","Stop the Application Server",

		"SHOW_RELOAD_STATUS","Reload Status",

                "REBOOT","Reboot the Server",
                "CONFIRMED_REBOOT","Server Reboot",

		"HALT","Shutdown the Server",
		"CONFIRMED_HALT","Server Shutdown",

		"RELOAD","Reload and Reset The Demo Environment",
		"CONFIRMED_RELOAD","Demo data reload",

		"JABBER_START","Start the Jabber Instant Messaging Server",
		"JABBER_STOP","Stop the Jabber Instant Messaging Server",
		"CONFIRMED_JABBER_START","Start the Jabber Instant Messaging Server",
		"CONFIRMED_JABBER_STOP","Stop the Jabber Instant Messaging Server",

		"GATEWAY_START","Start the Gateway",
		"GATEWAY_STOP","Stop the Gateway",
		"CONFIRMED_GATEWAY_STOP","Stop the Gateway",
		"CONFIRMED_GATEWAY_START","Start the Gateway"

		 );

%EVENT_ACTION= (
                "SHOW_RELOAD_STATUS",	"&RELOAD_STATUS();",

		"GATEWAY_START"," &confirmEvent()",
		"GATEWAY_STOP", "&confirmEvent()",

		"APPSRV_START"," &confirmEvent()",
		"APPSRV_STOP", "&confirmEvent()",

		"JABBER_START"," &confirmEvent()",
		"JABBER_STOP", "&confirmEvent()",

                "REBOOT",	"&confirmEvent()",
		"HALT",		"&confirmEvent()",
		"RELOAD",	"&confirmEvent()",

		"CONFIRMED_APPSRV_START"," &runJob(\$APPSRV_SPOOL, 'startup.sh');",
		"CONFIRMED_APPSRV_STOP", " &runJob(\$APPSRV_SPOOL,'shutdown.sh');",

		"CONFIRMED_GATEWAY_START"," &runJob(\$GW_SPOOL, 'gwStart');",
		"CONFIRMED_GATEWAY_STOP", " &runJob(\$GW_SPOOL,'ipcDriver ProcCtl SHUTDOWN');",

		"CONFIRMED_JABBER_START","&runJob(\$ROOT_SPOOL,'/global/vendor/apache/demo/scripts/jabber start');",
		"CONFIRMED_JABBER_STOP","&runJob(\$ROOT_SPOOL,'/global/vendor/apache/demo/scripts/jabber stop');",

		"CONFIRMED_REBOOT","&runJob(\$ROOT_SPOOL,'/usr/sbin/init 6');",
		"CONFIRMED_HALT","&runJob(\$ROOT_SPOOL,'/usr/sbin/init 0');",

		"CONFIRMED_RELOAD","&CONFIRMED_RELOAD();"

		 );

%EVENT_TEXT= (
		"APPSRV_STOP", "<B>STOP</B> the vOacis Application Server (CATALINA)",
		"APPSRV_START", "<B>START</B> the vOacis Application Server (CATALINA)",
		"SHOW_RELOAD_STATUS","Displays the Status of a Data Reload in progress",
                "GATEWAY_STOP","This will <B>STOP</B> the gateway. No further transaction can get into the database.",
                "GATEWAY_START","This will <B>START</B> the gateway. Transactions CAN go to the database.",
                "REBOOT","This will cause the Server to <B>SHUTDOWN and RESTART</B>.",
		"HALT","This will cause the Server to <B>SHUTDOWN</B> and <B><U>_NOT_</U> RESTART</B>.\nThis is the safe procedure to power off the server.\nPlease wait a couple of minutes before turning power OFF.",
		"RELOAD","This will cause all the data to be reset.\nIt will go back to the same state as when installed.\n<B>MAKE SURE THAT ALL WORKSTATIONS HAVE STOPPED USING THE APPLICATION BEFORE PROCEEDING</B>\n"
		 );

##
# Currenlty we only deal with GET requests
##
if( $ENV{REQUEST_METHOD} eq "GET" ) {

	# If there is no EVENT, this is must be the first submission to this script.
	# Print the main page
	if( ! $EVENT) { &print_main(); }
	# Else: Check what the requested EVENT is and process it accordingly
	elsif( $EVENT_ACTION{$EVENT} ) {
		eval $EVENT_ACTION{$EVENT};
	} else {
		&noop();
	}

} elsif( $ENV{REQUEST_METHOD} eq "POST" ) {
	&noop();	
} else {
	&noop();	
}

exit(0);


#################              #############################

sub noop {

print <<EOH;
<HTML>
<HEADER>
</HEADER>
<BODY BGCOLOR=WHITE>
<PRE>
<FONT COLOR=RED SIZE=+2>
NO IMPLEMENTATION FOR [$EVENT] -> [$VALID_EVENTS{$EVENT}]
</FONT>
</PRE>
</BODY>
</HTML>
EOH

} #EndSub

sub confirmEvent {

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
<H3>Request Confirmation: $VALID_EVENTS{$EVENT}</H3>
<FONT COLOR=CYAN SIZE=+1>
<PRE>$EVENT_TEXT{$EVENT}</PRE>
</FONT>
<FORM ACTION="$ENV{SCRIPT_NAME}"  METHOD=GET NAME="CONFIRM">
<INPUT TYPE=HIDDEN NAME="EVENT" VALUE="CONFIRMED_$EVENT">
EOH
print <<EOH;
<INPUT TYPE=SUBMIT VALUE="YES PROCEED">
</FORM>
</BODY>
</HTML>
EOH
	
}

sub print_main {

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
<H3>Server Environment Control Options</H3>
<UL>
<DL>
EOH
foreach $k (@DISPLAY_EVENTS) {
print <<EOH;
<LI><DT><A HREF='$ENV{SCRIPT_NAME}?EVENT=$k'>$VALID_EVENTS{$k}</A>
<DD>$EVENT_TEXT{$k}<BR><P>
EOH
}
print <<EOH;
</DL>
</UL>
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


sub CONFIRMED_REBOOT {

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
<H2>Rebooting Server</H2>
EOH

$CMD="$INIT 6";

$next=&getNextSpoolNum($ROOT_SPOOL);
&pushSpoolRequest($ROOT_SPOOL,$next,$CMD);

if( $ERRORSTR ) {
print "<PRE>$ERRORSTR</PRE>";
} else {

print <<EOH;
<H4>Reboot is scheduled</H4>
EOH
}

print <<EOH;
</BODY>
</HTML>
EOH

}


sub CONFIRMED_HALT {

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
<H2>$VALID_EVENTS{$EVENT}</H2>
EOH

$CMD="$INIT 0";

$next=&getNextSpoolNum($ROOT_SPOOL);
&pushSpoolRequest($ROOT_SPOOL,$next,$CMD);

if( $ERRORSTR ) {
print "<PRE>$ERRORSTR</PRE>";
} else {

print <<EOH;
<H4>Shutdown is scheduled</H4>
EOH
}

print <<EOH;
</BODY>
</HTML>
EOH

}


sub CONFIRMED_RELOAD {

$URL ="$ENV{SCRIPT_NAME}?EVENT=SHOW_RELOAD_STATUS";
$ANCHOR="<A HREF='$URL'>$VALID_EVENTS{SHOW_RELOAD_STATUS}</A>";

if( -f $RELOAD_STATUS_FILE ) {
 $msg="<H4>REALOD STATUS FILE EXISTS<H4>";
 $msg.="Please check that there is Reload in Progress: $ANCHOR ";
 $meta="<META HTTP-EQUIV=\"refresh\" content=\"10;URL=$URL\">";
} else {

 $CMD="$RELOAD_DEMO $RELOAD_STATUS_FILE\n";
 $next=&getNextSpoolNum($ROOT_SPOOL);
 &pushSpoolRequest($ROOT_SPOOL,$next,$CMD);

 if( $ERRORSTR ) {
  $msg="<PRE>$ERRORSTR</PRE>";
 } else {
   $msg="<H4>$VALID_EVENTS{$EVENT} is now active</H4>";
   $msg .="\nPlease Wait for the Status Page to load $ANCHOR";
   $meta="<META HTTP-EQUIV=\"refresh\" content=\"10;URL=$URL\">";
 }

} #End Sub

print <<EOH;
<HTML>
<HEADER>
$meta
</HEADER>
<BODY BGCOLOR=WHITE>
<H2>$VALID_EVENTS{$EVENT}</H2>
$msg
</BODY>
</HTML>
EOH

}


sub RELOAD_STATUS {

$date = `date`;
chomp($date);

if( -f $RELOAD_LOG_FILE ) {
 $RELOAD_LOG=`tail -15 $RELOAD_LOG_FILE`;
 chomp($RELOAD_LOG);
}

if( -f $RELOAD_STATUS_FILE ) {


	$status=`cat $RELOAD_STATUS_FILE`;
	chomp($status);
	if( $status =~ /STARTED/ ) {
		$STS = "COMPLETED";
		$msg ="The reload is now <B>COMPLETED</B><BR>";
		$msg .= "\nLast status\n";
		$msg .= "<HR ALIGN=LEFT WIDTH=50%>$status\n<HR ALIGN=LEFT WIDTH=50%>";
		$msg .= "Please go ahead and use the system.";

		$CMD="rm $RELOAD_STATUS_FILE\n";
		$next=&getNextSpoolNum($ROOT_SPOOL);
		&pushSpoolRequest($ROOT_SPOOL,$next,$CMD);
	} else {
	$STS = "WAITING";
	
	@STAT=split(/ /,$status);
	$LSTATUS=$STAT[0].$STAT[1];
	$count=$in{LAST_COUNT};
	$count=1 if( ! $count );
	$last_status=$in{LAST_STATUS};

	if( $last_status eq $LSTATUS ) {
		$count++;
	}

	$msg ="<B>Please Wait until the reload is COMPLETED</B><BR>";
	$msg .= "\nCurrent status ($date)";
	$msg .= "<HR ALIGN=LEFT WIDTH=50%>$status\n<HR ALIGN=LEFT WIDTH=50%>";
	

	$URL ="$ENV{SCRIPT_NAME}?EVENT=SHOW_RELOAD_STATUS&LAST_COUNT=$count&LAST_STATUS=$LSTATUS";
	$meta="<META HTTP-EQUIV=\"refresh\" content=\"4;URL=$URL\">";

	 for($i=0; $i < $count; $i++) {
		$msg .= "X";
	 }

	$msg .= "\n<BR><HR ALIGN=LEFT WIDTH=70%>$RELOAD_LOG\n<HR ALIGN=LEFT WIDTH=70%>" if ( $RELOAD_LOG );

	}
} else {
	$STS = "NONE";
	$msg= "Unable to locate status file.";	
}

print <<EOH;
<HTML>
<HEADER>
$meta
</HEADER>
<BODY BGCOLOR=WHITE>
<H2>$VALID_EVENTS{$EVENT} - $STS</H2>
<PRE>
$msg
</PRE>
</BODY>
</HTML>
EOH

}


sub runJob {

local($SPOOL,$CMD) = @_;

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
<H2>$VALID_EVENTS{$EVENT}</H2>
<PRE>
$EVENT_TEXT{$EVENT}
</PRE>
EOH

local($next);

$next=&getNextSpoolNum($SPOOL);
&pushSpoolRequest($SPOOL,$next,$CMD);

if( $ERRORSTR ) {
print "<PRE>$ERRORSTR</PRE>";
} else {

print <<EOH;
<H4>Event is Sceduled.</H4>
EOH
}

print <<EOH;
</BODY>
</HTML>
EOH
	
}
