package HL7Seg;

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


	my(@ar) = split(/\|/,$data);
	$self->{'FIELDS'}= \@ar;

	$self->{'NAME'}=@ar[0];

	bless $self,$class;

	++$InstanceCount;

	carp "Created $self " if( $Debug >= 3);

	return $self;
}

sub InstanceCount {
	return $InstanceCount;
}

sub name { 
	my $self = shift;
	$self->{NAME};
}

sub data { 
	my $self = shift;
	$self->{DATA};
}

# Returns the SEGMENTS
sub fields { 
	my $self = shift;
	$self->{FIELDS};
}

sub getFieldCount {
	my($self,$fnum) = @_;
	local @fields = @{ $self->{FIELDS}};
	return scalar(@fields);
}

sub getField {
	my($self,$fnum) = @_;
	local @fields = @{ $self->{FIELDS}};
	@fields[$fnum];
}



sub END {
}


sub DESTORY {
	my $self = shift;
	carp "Destroying $self " if( $Debug >=2  );
	--$InstanceCount;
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
