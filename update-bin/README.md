# Updating Currency Lists

## Prerequisites

### Commands

Ensure the following commands are installed:
jq
http

```bash
brew install http jq
```

### Perl Modules

Ensure the following Perl modules are installed:
LWP/Simple.pm

```bash
sudo cpan install LWP JSON Image::Grab LWP::Protocol::https
```

## Updating
Then update the currency lists and icons 

```bash
cd update-bin 

http "https://www.cryptocompare.com/api/data/toplistvolumesnapshot/?limit=ALL&symbol=usd" | jq > toplist.json 

http "https://min-api.cryptocompare.com/data/all/coinlist" | jq > all.json 

./createCryptoFile.pl

jq -s 'reduce .[] as $x ([]; . + $x)' fiat_currencies.json crypto_currencies.json > ../currencies.json

./downloadImages.pl
```

## Get Counts

```bash
cat fiat_currencies.json| jq '. | length'
cat crypto_currencies.json| jq '. | length'
```

## Troubleshooting

Default mirrors were not working on MacOs.

```bash
cpan
o conf urllist
o conf urllist http://ftp.wayne.edu/CPAN/ http://mirror.uic.edu/CPAN/ http://cpan.cs.utah.edu/ http://mirror.cogentco.com/pub/CPAN/
o conf commit
```


See also this [Article](https://www.perl.com/article/44/2013/10/20/Find-CPAN-mirrors-and-configure-the-local-CPAN-mirror-list/).
