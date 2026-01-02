# test app write by python. 
# has a UI interface.
# has an input field for key in serial unmber.
# has 8 input filed ,means the output measure value for "OUT1" ~ "OUT8".
# can read in a config.ini file to set the OUT1 ~ OUT8 value high limit and low limit value.
# when the OUT1 ~OUT8 key in value lower then the low limit value, show the value in blue. color, when the OUT1 ~OUT8 key in value bigger than the high limit value, show the value in red color. 
# on the interface right bottom, add a button called "measured", after press this button, save the current serial namber, OUT1 ~ OUT8 value , and the PASS/FAIL message, save thme to a CSV file , filename can be today daytime when first generate.