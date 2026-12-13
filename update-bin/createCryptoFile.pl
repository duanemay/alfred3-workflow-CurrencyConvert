#!/usr/bin/env perl
use LWP::Simple;                # From CPAN
use JSON qw( decode_json );     # From CPAN
use Data::Dumper;               # Perl core module
use strict;                     # Good practice
use warnings;                   # Good practice
use Image::Grab;
use Scalar::Util qw(looks_like_number);

local $/; #enable slurp

my $all_json;
{
    my $file = "all.json";
    open my $fh, "<", $file;
    my $text = <$fh>;
    close $fh;
    $all_json = decode_json( $text ) || die "Couldn't Parse: $file\n";
}

my $top_json;
{
    my $file = "toplist.json";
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
    my $valuePerCoin = looks_like_number $values[6] ? $values[6] : 0;
    my $numberCoins = looks_like_number $values[9] ? $values[9] : 0;
    my $thisMatketCap = $numberCoins * $valuePerCoin;
    $matketCap{$coinName} = $thisMatketCap;
}

print "Writing crypto_currencies.json\n";
open FILE, "> crypto_currencies.json";
binmode(FILE, ":utf8");

my @keys = keys %{$all_json->{'Data'}};
@keys = sort { my $d = $matketCap{$b} || 0; my $c = $matketCap{$a} || 0; return $d <=> $c } @keys;

print FILE "[\n";
my $cy;
my @list;
foreach $cy ( @keys ) {
    my $object = $all_json->{'Data'}->{$cy};
    my $coinName = $object->{"CoinName"};
    my $symbol = $object->{"Symbol"};
    my $cap = $matketCap{$symbol} || 0;


    print FILE qq!\t{\n\t\t"type": "crypto",\n\t\t"symbol": "$symbol",\n\t\t"name": "$coinName",\n\t\t"cap": $cap\n\t},\n!;
}
print FILE "]";
close FILE;