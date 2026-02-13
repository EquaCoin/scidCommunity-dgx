#!/usr/bin/env tclsh
# Fix for the optable Opening Report bug
# This script patches the optable.tcl file to properly reference global variables

set filename "tcl/tools/optable.tcl"

if {![file exists $filename]} {
    puts "Error: Cannot find $filename"
    puts "Please run this script from the scidCommunity directory"
    exit 1
}

# Read the file
set fd [open $filename r]
set content [read $fd]
close $fd

# Check if already patched
if {[string match "*::optable::MaxGames*" $content]} {
    puts "File appears to already be patched or uses a different format."
    exit 0
}

# Replace $::optable(ExtraMoves) with $::optable::ExtraMoves
# and $::optable(MaxGames) with $::optable::MaxGames
set oldContent $content

# Fix: The issue is that $::optable(ExtraMoves) should reference the global optable array
# not the ::optable namespace
# The correct fix is to remove the :: prefix for these global array variables

set content [string map {
    {$::optable(ExtraMoves)} {$optable(ExtraMoves)}
    {$::optable(MaxGames)} {$optable(MaxGames)}
} $content]

if {$content eq $oldContent} {
    puts "No changes needed or pattern not found."
    exit 0
}

# Backup original file
file copy -force $filename "$filename.bak"

# Write patched content
set fd [open $filename w]
puts $fd $content
close $fd

puts "Successfully patched $filename"
puts "Backup saved to: $filename.bak"
