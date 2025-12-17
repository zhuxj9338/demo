package HL7Factory;

use HL7Msg;

use Carp;

$Debug=0;

##
# Given an HL7 BB file,
# Read each transaction and pass contents to function store_hl7_tr
##
sub loadBBFile {

my($self,$bbfilename) = @_;
my($total,$msgBuff);

$total=0;

if( -f $bbfilename ) {
        open(BBFILE,"<$bbfilename") || die("Unable to open file ($bbfilename): $!");
        while(<BBFILE>) {
                 if( /^\n/ ) { # Empty Line (Indicates end of message >MSH...<\n
                  $total = createHL7MsgFromBB($self,$msgBuff);
                  $msgBuff = "";
                 } else {
                        $msgBuff .= $_; # Append to current message buffer
                 }
        } #EndWhile
        close(BBFILE);

} #EndIf

 return $total;

} #EndSub


sub createHL7MsgFromBB {
	my($self,$datastream) = @_;

        $datastream =~ s/^>//g;         # Strip away leading >
        $datastream =~ s/<$//g;         # Strip away trailling <
        $datastream =~ s/\n\s+//g;      # Join continuation lines
        $datastream =~ s/\n//g;         # Remove line feeds
        $datastream =~ s/\r//g;                 # Remove all real CR
        $datastream =~ s/\\013/\r/g;    # replace CR escape sequences with real CR's

	push(@msg_list,HL7Msg->new($datastream));

	return scalar(@msg_list);
} #EndSub saveBB



sub HL7MsgCount {
	return scalar(@msg_list);
}

sub getHL7Msg {
	my($self,$num) = @_;
	my($tr);
	$tr = @msg_list[$num];
}

sub END {
}

sub DESTORY {
	my $self = shift;
	carp "Destroying $self " if( $Debug >=2  );
}

sub debug {
	my $self = shift;
	if( @_ ) {
	   my $level = shift;
	   $Debug = $level;
	}
	$Debug;
}

1;
