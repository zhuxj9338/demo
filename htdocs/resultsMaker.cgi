#!/usr/bin/perl

require 'cgi-lib.pl' || die ("Could not open cgi-lib.pl");

########################################################################
# Load all the common settings and command definitions that will be used in this script.
#

require '/global/vendor/apache/demo/scripts/common.pl' || die ("Could not open common.pl");

########################################################################

# $DEBUG=2;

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
	if( ! $EVENT) { &print_main(); }
	# Else: Check what the requested EVENT is and process it accordingly
	elsif( $EVENT eq "MAKEDATA" ) { &respond_makedata();	}
	elsif( $EVENT eq "SELECTTEMPLATE" ) { &print_datasource_and_templates();	}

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

sub make_template_fileList() {

opendir(tmplt,"$TEMPLATE_DIR") || die("Could not open dir ($!): $TEMPLATE_DIR");

 local($ALL_OPTIONS);
 while($entry = readdir tmplt) {
	$filename = $TEMPLATE_DIR."/".$entry;
	next if( $filename =~ /$settings_file/ );
	if( -f $filename ) {
		$result_count++;
		$OPTION="";
		$OPTION=" SELECTED " if ($result_count==1);
		$ALL_OPTIONS .= "<OPTION $OPTION>$entry\n";
		$RESULTS{$entry}++;
	}
 }

 closedir(tmplt);
 return $ALL_OPTIONS;

} #EndSub

sub make_template_dirList() {

 opendir(tmplt,"$TEMPLATE_DIR") || die("Could not open dir ($!): $TEMPLATE_DIR");
 local($ALL_OPTIONS);
 $ALL_OPTIONS='';
 while($entry = readdir tmplt) {
	$filename = $TEMPLATE_DIR."/".$entry;
	next if( $filename =~ /\./ );
	next if( $filename =~ /\.\./ );
	next if( $filename =~ /CVS/ );
	if( -d $filename ) {
		$result_count++;
		$OPTION="";
		$OPTION=" SELECTED " if ($result_count==1);
		$ALL_OPTIONS .= "<OPTION $OPTION>$entry\n";
		# ${$entry}++;
	}
 }

 closedir(tmplt);
 return $ALL_OPTIONS;

} #EndSub

sub load_datasource {

 local($tr_num,$i);

 $tr_num = &loadBB($HL7_DATASOURCE);

 for( $i = 0; $i < $tr_num ; $i++ ) {
        local $msg = @msg_list[$i];
        &mine_data($msg,$i);
 } #EndForEach

 $DATASOURCE_TR=$i;

 return $i;

}

##
# Returns the display data for a given $dh  (DataHolder) 
# as per settings  from @SELECTION_DISPLAY and $SELECTION_DISPLAYFORMAT
##
sub getDataSourceDisplay {
 
 local($DH) = @_;

 local(@DISPLAY_DATA,$displayelement);

 $KEY=$DH->get($SELECTION_KEY);

  return if( ( ! $KEY ) || ( length($KEY) < 1 ) );

  for $displayelement (@SELECTION_DISPLAY) {
	# print "Getting ($displayelement) = (".$DH->get($displayelement).")<BR>\n";
	push(@DISPLAY_DATA,$DH->get($displayelement));
  }

  return sprintf($SELECTION_DISPLAYFORMAT,@DISPLAY_DATA);

}

sub make_datasource_list() {

 &load_datasource();

 @all = @{ DataHolder->getAll() };

 local($ALL_OPTIONS,@DISPLAY_DATA);

 for $dh (@all) {

	$DISPLAY= &getDataSourceDisplay($dh);
	next if ( ! $DISPLAY || length($DISPLAY) < 1 );


	$OPTION="";
	$OPTION=" SELECTED " if( $datasource_count == 1 );
	$ALL_OPTIONS .= "<OPTION VALUE=\"$KEY\" $OPTION>$DISPLAY\n";

	# $datasource_count++;
	# $ALL_OPTIONS .= "<OPTION VALUE=\"$KEY\" $OPTION>$datasource_count - $DISPLAY\n";

 }

 return $ALL_OPTIONS;

} #End

sub print_main() {

$OPTIONS=&make_template_dirList();

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
<TABLE WIDTH=100% BORDER=1>

<FORM ACTION="$ENV{SCRIPT_NAME}"  METHOD=GET NAME="SELECTTEMPLATE">
<INPUT TYPE="HIDDEN" NAME="EVENT" value="SELECTTEMPLATE">
<TR><TD COLSPAN><H4>Please Select Template Work Area<H4></TD></TR>
<TR>
<TD>
<SELECT WIDTH=100% NAME="TEMPLATE" SIZE=5>
$OPTIONS
</SELECT>
</TD>

<TR><TD ALIGN=RIGHT COLSPAN=2><INPUT TYPE=SUBMIT VALUE="NEXT >>"></TD></TR>
</FORM>
</TABLE>
<BODY>
</HTML>
EOH

} #End Sub

sub check_settings() {

$TEMPLATE=$in{TEMPLATE};
$TEMPLATE_DIR.="/$TEMPLATE";
$settings_file = $TEMPLATE_DIR."/settings.pl";

if( ! $TEMPLATE ) {
	$ERROR .= "\tNO SELECTED TEMPLATE?\n";
}

if( ! -d $TEMPLATE_DIR ) {
	$ERROR .= "\tTEMPLATE DIRECTORY DOES NOT EXIST?\n";
}

if( ! -f $settings_file ) {
	$ERROR .= "\tTEMPLATE DIRECTORY DOES NOT HAVE A SETTINGS file?\n\t($settings_file)?\n";
} else {
   require $settings_file ||  ($ERROR.="Unable to load Settings file: $settings_file ($!)");
}

} #EndSub

sub printERROR {

print <<EOH;
<PRE>
<FONT COLOR=RED>
ERROR:
$ERROR\n
</FONT>
</PRE>
EOH

} #EndSub


sub print_datasource_and_templates() {

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
EOH

&check_settings();

if( $ERROR ) {
	&printERROR();
	return;
}

$TEMPLATE_FILE_OPTIONS=&make_template_fileList();
$DATASOURCE_OPTIONS=&make_datasource_list();

print <<EOH;
<TABLE WIDTH=100% BORDER=1>
<FORM ACTION="$ENV{SCRIPT_NAME}"  METHOD=GET NAME="MAKEDATA">
<INPUT TYPE="HIDDEN" NAME="EVENT" value="MAKEDATA">
<INPUT TYPE="HIDDEN" NAME="TEMPLATE" value="$TEMPLATE">
<TR><TH COLSPAN=2>TEMPLATE WORK AREA: $in{TEMPLATE}</TH></TR>
<TR><TH>Data Source ($DATASOURCE_TR)</TH><TH>Templates</TH></TR>
<TR>
<TD>
<SELECT NAME="DATASOURCE" SIZE=10>
$DATASOURCE_OPTIONS
</SELECT>
</TD>
<TD>
<SELECT NAME="TEMPLATEFILE" SIZE=10>
$TEMPLATE_FILE_OPTIONS
</SELECT>
</TD>
</TR>
<TR><TH ALIGN=RIGHT COLSPAN=2><INPUT TYPE=SUBMIT VALUE="NEXT >>"></TH></TR>
</FORM>
</TABLE>
<BODY>
</HTML>
EOH

} #End Sub print_datasource_and_templates



##
# Locates the Data and a Template, merge and kick a job to process in the gateway
##
sub respond_makedata() {

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
EOH

&check_settings();

$TEMPLATE_FILE_OPTIONS=&make_template_fileList();

$TEMPLATE_FILE="$TEMPLATE_DIR/$in{TEMPLATEFILE}";

if( ! $in{TEMPLATEFILE} || ( ! -f $TEMPLATE_FILE )) {
   $ERROR .= "\tNone existing template or file? ($in{TEMPLATEFILE}) : ($TEMPLATE_FILE)\n";
}

$DATASOURCE=$in{DATASOURCE};

if( ! $in{DATASOURCE} ) {
   $ERROR .= "\tNo Selected Data Source? ($in{DATASOURCE})\n";
}

if( $ERROR ) {
	printERROR();
	return;
}

 &load_datasource();

 ## Find the Transaction in question

 @all = @{ DataHolder->getAll() };

FIND_DATASOURCE:
 for $dh (@all) {

	$datasource_count++;

	$KEY=$dh->get($SELECTION_KEY);

	next if( ( ! $KEY ) || ( length($KEY) < 1 ) );

	if( $KEY eq $DATASOURCE ) {
		$FOUND=$dh;
		last FIND_DATASOURCE;
	} 


 } #EndFor

 if( ! $FOUND ) {
   $ERROR .= "\tNo Selected Data Source? ($in{DATASOURCE})\n";
 } else {
#	print "FOUND ($FOUND): ".$FOUND->get($SELECTION_KEY)."\n";
 }

 if( $ERROR ) {
	printERROR();
	return;
 }

 $DISPLAY=&getDataSourceDisplay($FOUND);

 if( ! $DISPLAY || length($DISPLAY) < 1 ) {
   $ERROR .= "\tUnable to get DISPLAY information for DATASOURCE($in{DATASOURCE})\n";
 }

 if( $ERROR ) {
	printERROR();
	return;
 }

print <<EOH;
<HTML>
<BODY BGCOLOR=WHITE>
<CENTRE>
<TABLE WIDTH=100% BORDER=1>
<TR><TH>DATA SOURCE</TH><TH>TEMPLATE</TH></TR>
<TR>
<TH>$DATASOURCE<BR>\n$DISPLAY</TH>
<TH>$in{TEMPLATEFILE}</TH>
</TH></TR>
EOH


# Detemine result type 
$DATASOURCE_TYPE=$FOUND->get($SELECTION_CATEGORY_KEY);

if( ! $DATASOURCE_TYPE || length($DATASOURCE_TYPE) < 1 ) {
   $ERROR .= "\tUnable to find DATASOURCE_TYPE\n\tUsing SELECTION_CATEGORY_KEY($SELECTION_CATEGORY_KEY) for DATASOURCE($in{DATASOURCE})\n";
}

 if( $ERROR ) {
	printERROR();
	return;
 }

$DATASOURCE_CATEGORY=$RESULT_MAP{$DATASOURCE_TYPE};

if( ! $RESULT_MAP{$DATASOURCE_TYPE} ) { 
  $DATASOURCE_CATEGORY=$RESULT_MAP{"*"}; #Take the default
}


if( ! $DATASOURCE_CATEGORY || length($DATASOURCE_CATEGORY) < 1 ) {
   $ERROR .= "\tUnable to find DATASOURCE_CATEGORY\n\tUsing SELECTION_CATEGORY_KEY($SELECTION_CATEGORY_KEY) for DATASOURCE($in{DATASOURCE})\n";
}

 if( $ERROR ) {
	printERROR();
	return;
 }


# Read in the TEMPLATE
$content = `cat $TEMPLATE_FILE`;

# Prepare data
#$DATE=`date +'%Y%m%d%H%M%S'`;
#chomp($DATE);
# Put data in hashtable to be used for replacements
#$FOUND->save('DATE',$DATE);

print <<EOH;
<TR BGCOLOR=CYAN><TH COLSPAN=2><H5>$DATASOURCE_CATEGORY</H5</TH></TR>
<TR><TH>PROCESS</TH><TD>$RESULT_PROCS{$DATASOURCE_CATEGORY}</TD></TR>
<TR><TH>FILE</TH><TD>$RESULT_FILES{$DATASOURCE_CATEGORY}</TD></TR>

<TR BGCOLOR=CYAN><TH COLSPAN=2><H4>Data</H4></TH></TR>
<TR><TD COLSPAN=2>
<TABLE BORDER=1>
<TR><TH>ELEMENT</TH><TH>#</TH><TH>DATA</TH></TR>
EOH

 $BGCOLOR="BGCOLOR=PINK";

 print "<TR $BGCOLOR><TH COLSPAN=3>GLOBAL REPLACEMENTS</TH></TR>\n";
 $content=replaceData($content,$FOUND,\@HL7_TR_GLOBAL);


 print "<TR $BGCOLOR><TH COLSPAN=3>KEY REPLACEMENTS</TH></TR>\n";
 $content=replaceData($content,$FOUND,\@HL7_TR_SUB_KEYS);

 ## Make the runtime data
 print "<TR $BGCOLOR><TH COLSPAN=2>GENERATE RUNTIME DATA</TH></TR>\n" if($DEBUG > 1);
 local($runtime_key,$runtime_value);
 foreach $runtime_key (keys %HL7_TR_RUNTIME) {
	$runtime_value = eval $HL7_TR_RUNTIME{$runtime_key}.";";
	$FOUND->save($runtime_key,$runtime_value);
	print "<TR><TH ALIGN=LEFT>$runtime_key</TH><TD>$runtime_value</TD></TR>\n" if($DEBUG > 1);
 }


 @runtime_array=(reverse sort keys %HL7_TR_RUNTIME);

 print "<TR $BGCOLOR><TH COLSPAN=3>RUNTIME REPLACEMENTS</TH></TR>\n";
 $content=replaceData($content,$FOUND,\@runtime_array);


#foreach $element (reverse sort keys %HL7_TR_RUNTIME) {
#	undef $DATA;
#	$DATA=$FOUND->get($element);
#	print "<TR><TH ALIGN=LEFT>$element</TH>";
#	if($DATA) {
#		$content =~ s/\$$element/$DATA/g;
#		print "<TR><TH ALIGN=LEFT>$element</TH><TD>$DATA</TD></TR>\n";
#	} 
#} #EndForEach

#print "<TR><TH COLSPAN=2>INLINE EVAL</TH></TR>\n";
# eval "\$content=\"$content\";";

#if( $content =~ /START_CODE\[(.*)\]END_CODE/ ) {
#     $code=$1;
#     $value = eval $code;
#     $content =~ s/START_CODE\[($code)END_CODE/$value/g;
#     print "<TR><TH ALIGN=LEFT>$code</TH><TD>$value</TD></TR>\n";
#}

#while( $content =~ /CODE\(.*\)/ ) {
#     print "<TR><TH ALIGN=LEFT>$1</TH><TD>WILL EVAL</TD></TR>\n";
#}


# Process all replacements on HL7_TR_GLOBAL
#for( $k = 0; $k < scalar(@HL7_TR_GLOBAL); $k++ ) {
#	$element = @HL7_TR_GLOBAL[$k];
#	undef $DATA;
#	$DATA=$FOUND->get($element);
#	if($DATA) {
#		$content =~ s/\$$element/$DATA/g;
#		print "<TR><TH ALIGN=LEFT>$element</TH><TD>$DATA</TD></TR>\n";
#	}
#}
# Process all replacements on HL7_TR_SUB_KEYS
#for( $k = 0; $k < scalar(@HL7_TR_SUB_KEYS); $k++ ) {
#	$element = @HL7_TR_SUB_KEYS[$k];
#	undef $DATA;
#	$DATA=$FOUND->get($element);
#	if($DATA) {
#		$content =~ s/\$$element/$DATA/g;
#		print "<TR><TH ALIGN=LEFT>$element</TH><TD>$DATA</TD></TR>\n";
#	}
#}

print <<EOH;
</TABLE>
</TD></TR>
EOH

$DEBUG=1;

if ( $DEBUG >=1 ) {
print <<EOH;
<TR BGCOLOR=CYAN><TH COLSPAN=2><H4>Resulting Transaction:</H4></TH></TR>
<TR><TD COLSPAN=2 ALIGN=LEFT><PRE>$content</PRE></TD></TR>
EOH
}

$next = &getNextSpoolNum($GW_SPOOL);


# Content now is ready for output
$outputfilename = "$GW_SPOOL/$next.$RESULT_FILES{$DATASOURCE_CATEGORY}";
open(OUT,">$$outputfilename");
print OUT $content;
close(OUT);

$copycmd="$CP $outputfilename $RESULT_DIR/$RESULT_FILES{$DATASOURCE_CATEGORY}";

$runcmd ="$runGwProc $RESULT_PROCS{$DATASOURCE_CATEGORY}";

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
	
print <<EOH;
</TABLE>
</CENTRE>
<BODY>
</HTML>
EOH

} #End Sub respond_makedata

sub replaceData {

 local($CONTENT,$DATAHOLDER,$ARRAY_REF) = @_;

 local($element,$DATA,$replaced);

 foreach $element (reverse sort @{ $ARRAY_REF }) {
	undef $DATA;
	$DATA=$DATAHOLDER->get($element);
	if($DATA) {

		$replaced=0;

		while( $CONTENT =~ /\$$element/ ) {
			$CONTENT =~ s/\$$element/$DATA/;
			$replaced++;
		}
		# $CONTENT =~ s/\$$element/$DATA/g;

		print "<TR><TD ALIGN=LEFT>$element</TD><TD>$replaced</TD><TD>$DATA</TD></TR>\n";
	} 
 } #EndForEach

 return $CONTENT;

}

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

