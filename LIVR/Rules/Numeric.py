#!/usr/bin/python
# -*- coding: utf-8 -*-
import re
import math
try:
    import constants
    import Helper
except ImportError:
    from . import constants
    from . import Helper

def basic_integer_check(func):
    def dec(obj, value, unuse, output):
        if constants.EMPTY_PRIMITIVE(value):
            return
        if not isinstance(value, constants.PRIMITIVE_LIST):
            return 'FORMAT_ERROR'
        return func(obj, value, unuse, output)
    return dec

def formatize_numeric_value(value):
    if isinstance(value, constants.STRING_TYPES):
        try:
            return int(value)
        except ValueError:
            pass
        try:
            return float(value)
        except ValueError:
            pass
    return value


# The numbers that float() reads, without "nan", "inf", "1_0" and non-ASCII digits
NUMBER_RE = re.compile(r'[+-]?(?:[0-9]+\.?[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z')

def to_finite_number(value):
    """Returns the value as a finite float, or None if it is not a number"""
    if isinstance(value, constants.STRING_TYPES) and not NUMBER_RE.match(value.strip()):
        return None
    try:
        number = float(value)
    except OverflowError:
        return None
    # NaN is never greater or less than a bound, so it would pass any of them
    if math.isnan(number) or math.isinf(number):
        return None
    return number


class Integer(object):
    def __init__(self, *args):
        pass

    @basic_integer_check
    def __call__(self, value, unuse, output):
        if not re.match(r"^-?[0-9]+\Z", constants.TO_STRING(value)):
            return 'NOT_INTEGER'
        output.append(int(value))

class PositiveInteger(object):
    def __init__(self, *args):
        pass

    @basic_integer_check
    def __call__(self, value, unuse, output):
        if not re.match(r"^[1-9][0-9]*\Z", constants.TO_STRING(value)):
            return 'NOT_POSITIVE_INTEGER'
        output.append(int(value))

class Decimal(object):
    def __init__(self, *args):
        pass

    @basic_integer_check
    def __call__(self, value, unuse, output):
        if not re.match(r"^-?(?:[0-9]+\.[0-9]+|[0-9]+)\Z", constants.TO_STRING(value)):
            return 'NOT_DECIMAL'
        output.append(formatize_numeric_value(value))

class PositiveDecimal(object):
    def __init__(self, *args):
        pass

    @basic_integer_check
    def __call__(self, value, unuse, output):
        if not re.match(r"^(?:(?:[0-9]*\.[0-9]+)|(?:[1-9][0-9]*))\Z", constants.TO_STRING(value)):
            return 'NOT_POSITIVE_DECIMAL'
        if float(value) <= 0:
            return 'NOT_POSITIVE_DECIMAL'
        output.append(formatize_numeric_value(value))

class MaxNumber(object):
    def __init__(self, *args):
        self._max_number = float(args[1])

    @basic_integer_check
    def __call__(self, value, unuse, output):
        number = to_finite_number(value)
        if number is None:
            return 'NOT_NUMBER'
        if number > self._max_number:
            return 'TOO_HIGH'
        output.append(formatize_numeric_value(value))

class MinNumber(object):
    def __init__(self, *args):
        self._min_number = float(args[1])

    @basic_integer_check
    def __call__(self, value, unuse, output):
        number = to_finite_number(value)
        if number is None:
            return 'NOT_NUMBER'
        if number < self._min_number:
            return 'TOO_LOW'
        output.append(formatize_numeric_value(value))

class BetweenNumbers(object):
    def __init__(self, *args):
        self._min_number = float(args[1])
        self._max_number = float(args[2])

    @basic_integer_check
    def __call__(self, value, unuse, output):
        number = to_finite_number(value)
        if number is None:
            return 'NOT_NUMBER'
        if number > self._max_number:
            return 'TOO_HIGH'
        if number < self._min_number:
            return 'TOO_LOW'
        output.append(formatize_numeric_value(value))

class MaxDecimals(object):
    def __init__(self, *args):
        if len(args) < 2:
            Helper.schema_error('max_decimals', 'a non-negative integer is required')
        self._max_decimals = Helper.non_negative_integer_argument('max_decimals', args[1])

    def __call__(self, value, unuse, output):
        if Helper.is_empty(value):
            return
        if not Helper.is_primitive(value):
            return 'FORMAT_ERROR'
        if isinstance(value, bool):
            return 'NOT_NUMBER'
        if isinstance(value, constants.STRING_TYPES):
            if not re.match(r'-?[0-9]+(?:\.[0-9]+)?\Z', value):
                return 'NOT_NUMBER'
            text = value
        else:
            text = Helper.string_form(value)
        # The output is a number, so it must be a finite double
        if to_finite_number(value) is None:
            return 'NOT_NUMBER'

        # Trailing zeros after the decimal point do not count
        fraction = text.partition('.')[2].rstrip('0')
        if len(fraction) > self._max_decimals:
            return 'TOO_MANY_DECIMALS'
        output.append(formatize_numeric_value(value))
