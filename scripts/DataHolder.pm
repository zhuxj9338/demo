package DataHolder;

$Debug=0;
$Instance=0;

sub new {

        my $proto = shift;
        my $class = ref($proto) || $proto;

        my $self = {};

	my $init_ref = shift;
	#print ref($init_ref)."\n";

	%INIT = %{$init_ref};

	local($k);
	# print "----------------- NEW --------------------\n";

	# print "Copy [".scalar(keys %INIT)."]\n";

	foreach $k (keys %INIT) {
		$self->{$k}=$INIT{$k};
	}

	$Instance++;

	$self->{INSTANCE} = $Instance;

	# print "Instance $Instance\n";

	push(@STORE,$self);

        bless $self,$class;

        return $self;
}


sub getAll {
	return \@STORE;
}

sub save {
        my($self,$name,$value) = @_;
	# print "Saving ($name) as ($value)\n";
        $self->{$name}=$value;
}

sub get {
        my($self,$name) = @_;
        return $self->{$name};
}

sub getInstanceCount {
	return $Instance;
}

sub END {
}

sub DESTORY {
	my $self = shift;
	$Instance--;
	print "Destroying $self " if( $Debug >=2  );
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
