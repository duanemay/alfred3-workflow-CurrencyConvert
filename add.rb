require 'net/http'
require 'uri'
require 'json'

output = Hash["items" => []]
data = JSON.parse(File.read('data.json'))
base = data['base']
units = data['units']

if !ARGV.empty?
    str = ARGV[0].lstrip.gsub('$', 'usd').gsub('¥', 'jpy').gsub('£', 'gbp').gsub('€', 'eur').downcase()
else
    str = ""
end

currencies = JSON.parse(File.read('currencies.json')) || []
# currencies = currencies.sort { |x, y| x["cap"].to_i <=> y["cap"].to_i }
currencies = currencies.sort_by { |x| [x["cap"].to_i] }.reverse

currencies.each do |item|
    if !(str.empty?) && !( item['symbol'].downcase().include?(str) || item['symbol'].downcase().include?(str) )
         next
    end

    if !units.include?(item['symbol'])
        temp = Hash[
            "title" => "#{item['name']}",
            "subtitle" => "#{item['symbol']}",
            "icon" => Hash[
                "path" => "icons/#{item['symbol']}.png"
            ],
            "arg" => "#{item['symbol']}"
        ]
        output["items"].push(temp)
    end
end

print output.to_json