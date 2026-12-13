#!/usr/bin/env perl
use LWP::Simple;                # From CPAN
use JSON qw( decode_json );     # From CPAN
use Data::Dumper;               # Perl core module
use strict;                     # Good practice
use warnings;                   # Good practice
use Image::Grab;

my $all_json;
{
    my $file = "all.json";
    open my $fh, "<", $file;
    my $json = <$fh>;
    close $fh;
    $all_json = decode_json( $json );
}

# you'll get this (it'll print out); comment this when done.
#print Dumper $decoded_json;

my $ua = LWP::UserAgent->new;
$ua->agent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36(KHTML, like Gecko) Chrome/59.0.3071.104 Safari/537.36");

my $cy;
foreach $cy ( keys %{$all_json->{'Data'}} ) {
    my $object = $all_json->{'Data'}->{$cy};
    my $symbol = $object->{"Symbol"};
    my $image = $object->{"ImageUrl"};

    if ( defined $image && $image =~ /png$/ ) {
        my $url = "https://www.cryptocompare.com" . $image;
        my $fileName = "../icons/" . $symbol . ".png";

        if ( -f $fileName ) {
            next;
        }
        print "Downloading $symbol $url to $fileName";

        my $req = HTTP::Request->new(GET => $url);
        my $response = $ua->request($req);
        if($response->is_success){
            open (FH, ">$fileName");
            binmode (FH);
            print FH $response->decoded_content;
            close (FH);

        } else {
            print $response->status_line, "\n";
        }

        print "\n"
     }
}
