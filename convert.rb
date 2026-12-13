require 'net/http'
require 'uri'
require 'json'

output = Hash["items" => []]
data = JSON.parse(File.read('data.json'))
defaultBase = data['base']
desiredUnits = data['units']

if !ARGV.empty?
    str = ARGV[0].lstrip.gsub('$', 'usd').gsub('¥', 'jpy').gsub('£', 'gbp').gsub('€', 'eur')
else
    str = ""
end

num = str.match(/^\d+/) || 1
num = num[0]
baseCurrency = str.match(/[a-zA-Z]{3,4}/)
baseCurrency = baseCurrency ? baseCurrency[0].upcase : defaultBase

uri = URI("https://min-api.cryptocompare.com/data/price?fsym=#{baseCurrency}&tsyms=#{desiredUnits.join(',')}")
result = JSON.parse(Net::HTTP.get(uri))
result.each do |toCurrency, value|
    if baseCurrency === toCurrency
        next
    end

    rate = "%g" % ("%.8f" % value)
    invRate = 1/value
    invRate = "%.8f" % invRate

    if num === 1
        title =  "1 #{baseCurrency} = #{rate} #{toCurrency}"
        subtitle = "1 #{toCurrency} = #{invRate} #{baseCurrency}"
    else
        amount = num.to_i*value
        amount = "%.8f" % amount

        title = "#{amount} #{toCurrency}"
        subtitle = "Rate: 1 #{baseCurrency} = #{rate} #{toCurrency}; 1 #{toCurrency} = #{invRate} #{baseCurrency}"
    end

    temp = Hash[
        "title" => title,
        "subtitle" => subtitle,
        "icon" => Hash[
            "path" => "icons/#{toCurrency}.png"
        ],
        "arg" => "#{amount}"
    ]
    output["items"].push(temp)
end

print output.to_json

def format_number(number)
  rounded = (number*100).to_i / 100.0
  if number == rounded
    printf "%.02f\n", number
  else
    printf "%g\n", number
  end
end