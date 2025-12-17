
##
# isLength($field,$max_len)
# Checks that a field's length is <= max_len
##
sub isLength {

        my($field,$max_len) = @_;


        if( length $field <= $max_len ) {
           return 1;
        } else {
           $ERROR="MaxLength > $max_len";
           return 0;
        }

} #EndSub


##
# Checks that $field is defined (Any non zero Value)
##
sub isRequired {
        my($field) = @_;

        if( $field ) {
                return 1;
        } else {
                $ERROR = "Required Field";
                return 0;
        }

} #EndSub


##
# Checks that $field has an Alpha Numeric value
##
sub isAlphaNum {

        my($field) = @_;

        if( $field =~ /\p{IsAlnum}/ ) {
                return 1;
        } else {
                $ERROR = "($field) Not Alpha Numeric";
                return 0;
        }
} #EndSub


##
# Checks that $field has an Numeric value
##
sub isNum {
        my($field) = @_;

        if( $field =~ /\p{IsAlnum}/  && (! ($field =~ /\p{IsAlpha}/))) {
                return 1;
        } else {
                $ERROR = "($field) Not Numeric";
                return 0;
        }
} #EndSub

##
# Check that a $field has a certain $value
##
sub hasValue {
        my($field,$value) = @_;

        #$field =~ s/\n//g;
        #$field =~ s/\r//g;

        if( $field eq $value ) {
                return 1;
        } else {
                $ERROR = "Field ($field) Does not match required value";
                return 0;
        }

} #EndSub

# Change this
sub matchPattern {
        my($field,$pattern) = @_;


        if( $field =~ /$pattern/ ) {
                return 1;
        } else {
                $ERROR = "Field ($field) Does not match pattern ($pattern)";
                return 0;
        }

} #EndSub

sub add_z {
 local($num) = @_;
 local($len);
 $len = length $num;
 if( $len lt 2 ) {
   return "0$num";
 } else { return "$num"; }
}

return 1;
