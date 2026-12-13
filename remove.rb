require 'net/http'
require 'uri'
require 'json'

output = Hash["items" => []]
data = JSON.parse(File.read('data.json'))
desiredUnits = data['units']

desiredUnits.each do |desiredUnit|
    temp = Hash[
        "title" => desiredUnit,
        "icon" => Hash[
            "path" => "icons/#{desiredUnit}.png"
        ],
        "arg" => "#{desiredUnit}"
    ]
    output["items"].push(temp)
end

print output.to_json