#!/usr/bin/env perl
use LWP::Simple;                # From CPAN
use JSON qw( decode_json );     # From CPAN
use Data::Dumper;               # Perl core module
use strict;                     # Good practice
use warnings;                   # Good practice
use Image::Grab;

local $/; #enable slurp

my $all_json;
{
    my $file = "examples/fiat_currencies.json";
    open my $fh, "<", $file;
    my $text = <$fh>;
    close $fh;
    $all_json = decode_json( $text ) || die "Couldn't Parse: $file\n";
}

my $top_json;
{
    my $file = "examples/toplist.json";
    open my $fh, "<", $file;
    my $text = <$fh>;
    $top_json = decode_json( $text ) || die "Couldn't Parse: $file\n";
    close $fh;
}

# comment this when done.
#print Dumper $all_json;
#print Dumper $top_json;
#print Dumper $top_json->{'Data'};

my %matketCap;
my $data;
foreach $data ( @{$top_json->{'Data'}} ) {
    my @values = split("~", $data);
    my $coinName = $values[2] || "UNKNOWN";
    my $valuePerCoin = $values[6] || 0;
    my $numberCoins = $values[9] || 0;
    my $thisMatketCap = $numberCoins * $valuePerCoin;
    $matketCap{$coinName} = $thisMatketCap;
}

print "Writing crypto_currencies.json\n";
open FILE, "> examples/crypto_currencies.json";
binmode(FILE, ":utf8");
print FILE "[";

my $cy;
my @list;
foreach $cy ( keys $all_json->{'Data'} ) {
    my $object = $all_json->{'Data'}->{$cy};
    my $coinName = $object->{"CoinName"};
    my $symbol = $object->{"Symbol"};
    my $cap = $matketCap{$symbol} || 0;

    print " $coinName $cap\n";

    print FILE qq!{ "type": "crypto", "symbol": "$symbol", "name": "$coinName", "cap": $cap },!;
}
print FILE "]";
close FILE;