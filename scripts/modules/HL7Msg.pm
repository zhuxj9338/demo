package HL7Msg;

use Carp;

$Debug=0;

$InstanceCount=0;

sub new {

	my $proto = shift;
	my $class = ref($proto) || $proto;


	# print "CLASS: $class \n" if ( $DEBUG );

	my($data) = shift;

	print "DATA($data)\n" if( $Debug >= 2 );

	my $self = {};

	$self->{'DATA'} = $data;

	my(@seg_ar) = split(/\r/,$data);

	my $segcount=scalar(@seg_ar);

	my $i;

	my @segments;

	for( $i=0; $i < $segcount; $i++ ) {
		push(@segments,HL7Seg->new(@seg_ar[$i]));
	}

	$self->{'SEGMENTS'}= \@segments;

	bless $self,$class;

	++$InstanceCount;

	carp "Created $self " if( $Debug >= 3);

	return $self;
}

sub InstanceCount {
	return $InstanceCount;
}

# Returns the datastream
sub data { 
	my $self = shift;
	$self->{DATA};
}

# Returns the SEGMENTS
sub segments { 
	my $self = shift;
	$self->{SEGMENTS};
}

sub getSegmentCount {
	my($self,$segnum) = @_;
	local @segs = @{ $self->{SEGMENTS}};
	return scalar(@segs);
}

sub getDetails {
	my($self,$request) = @_;
	my($sname,$fnum,$cnum) = split(/\./,$request);

	my($s,$scount,$fieldDetail);

	$scount = $self->getSegmentCount();
	for( $s = 0; $s < $scount; $s++ ) {
		$seg = $self->getSegment($s);
		if( $seg->name eq $sname ) {

			$fieldDetails = $fnum;
			$fieldDetails .= ".".$cnum if( $cnum );
			print "Match Segment Name, will get field ($fieldDetails)\n";

		}
	}

	return scalar(@segs);
}

sub getSegment {
	my($self,$segnum) = @_;
	local @segs = @{ $self->{SEGMENTS}};
	@segs[$segnum];
}

sub END {
#	carp "All hl7 are now dead" if( $Debug );
}

sub DESTORY {
	my $self = shift;
	carp "Destroying $self " if( $Debug >=2  );
	--$InstanceCount;
}

sub debug {

#	confess "usage: thing->debug(level)" unless @_ == 1;

	my $self = shift;
	if( @_ ) {
	   my $level = shift;
	   $Debug = $level;
	}
	$Debug;
}

1;
