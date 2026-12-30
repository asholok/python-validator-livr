
.. image:: https://github.com/asholok/python-validator-livr/actions/workflows/test.yml/badge.svg
    :target: https://github.com/asholok/python-validator-livr/actions/workflows/test.yml

======
README
======

NAME
====

LIVR.Validator - Lightweight validator supporting Language Independent Validation Rules Specification (LIVR)
    
    Python 2 and 3 compatible

SYNOPSIS
========

Common usage::

    from LIVR import Validator
    Validator.Validator.set_default_auto_trim(True)

    validator = Validator.Validator({
        'name':      'required',
        'email':     [ 'required', 'email' ],
        'gender':    { 'one_of' : ['male', 'female'] },
        'phone':     { 'max_length' : 10 },
        'password':  [ 'required', {'min_length' : 10} ],
        'password2': { 'equal_to_field' : 'password' }
    })
    
    valid_data = validator.validate(user_data)
    
    if valid_data:
        save_user_data(valid_data)
    else:
        some_error_handler(validator.get_errors())

You can use filters separately or can combine them with validation::

    validator = Validator.Validator({
        'email': [ 'required', 'trim', 'email', 'to_lc' ]
    })
    


Feel free to register your own rules::

    validator = Validator.Validator({
        'password': ['required', 'strong_password']
    })
    
    class StrongPassword(object):
        def __init__(self, *args):
            pass

        def __call__(self, value, unuse, *args):
            value == None or value == '':
                return

            if len(value) < 6:
                return 'WEAK_PASSWORD'

    validator.register_rules({ 'strong_password': StrongPassword})

Also you can use aliases for some case, but you must ensure that in aliase dict present required kyes 'rules' and 'name'::

    validator = Validator.Validator({
        'password': ['required', 'strong_password']
    })

    validator.register_aliased_rule({
        'name': 'strong_password',
        'rules': {'min_length' : 9},
        'error': 'WEAK_PASSWORD'
    }) 

DESCRIPTION
===========

See http://livr-spec.org for detailed documentation and list of supported rules.


Features:

 * Rules are declarative and language independent
 * Any number of rules for each field
 * Return together errors for all fields
 * Excludes all fields that do not have validation rules described
 * Has possibility to validatate complex hierarchical structures
 * Easy to describe and undersand rules
 * Returns understandable error codes(not error messages)
 * Easy to add own rules
 * Rules are be able to change results output ("trim", "nested_object", for example)
 * Multipurpose (user input validation, configs validation, contracts programming etc)

LIVR 2.5
========

The validator supports LIVR 2.5 (https://github.com/koorchik/LIVR/blob/master/drafts/v2.5.md, changes:
https://livr-spec.org/changes.html#v2-5). LIVR 2.5 only adds rules to LIVR 2.0, so the schemas of LIVR 2.0 keep
working, except for the small fixes in section 1 of the specification (see the notes below)::

    validator = Validator.Validator({
        'subscribe':  'boolean',
        'email':      ['email', { 'when': ['subscribe', ['boolean', { 'eq': True }], 'required'] }],
        'tags':       [{ 'split': ',' }, { 'list_length': [1, 10] }, 'unique'],
        'birth_date': { 'iso_date': { 'max': 'today' } },
        'starts_at':  { 'iso_datetime': { 'min': 'tomorrow' } },
        'vat':        { 'required_if': { 'company/country': 'UA' } },
        'server':     { 'or': ['hostname', 'ip'] }
    })

Rules added in LIVR 2.5: boolean, not_one_of, max_decimals, digits, starts_with, ends_with, contains, iso_datetime,
iso_time, required_if, when, keys, values, any, list_length, unique, split, uuid, ip, cidr, hostname, base64, hex,
digest, mongo_id, hex_color, mac, e164, semver, jwt, luhn, credit_card, iban. iso_date takes the bounds "min" and
"max" (added in LIVR 2.5).

 * A wrong argument of a rule (``{'boolean': 1}``, ``{'iso_date': 'today'}``) raises an exception when the validator
   is built: in ``validator.prepare()`` or in the first ``validator.validate()``.
 * The rules of an alias and of an "or" branch see the siblings of the field, so ``equal_to_field`` works there.
   The rules of a "list_of" item see no fields.
 * "today", "yesterday" and "tomorrow" are the current date in UTC, from ``time.time()``. To fix the time in tests,
   use freezegun or replace ``Dates.utc_now`` (a function that returns Unix time in seconds), as
   ``LIVR/test/case_handler.py`` does.
 * Booleans are "true" and "false" in string rules, so ``{'eq': True}`` accepts ``True`` and ``"true"``.
   ``eq``, ``one_of``, ``equal_to_field`` and the selectors of ``variable_object`` keep matching the form of 2.0,
   ``"True"`` and ``"False"``, too.
 * ``url`` rejects a dot after the host (``https://example.com.``, ``https://example.com./path``), host labels and
   top-level domains longer than 63 characters and ports above 65535. A dot in the path or the query is fine.
 * ``{'rule': None}`` is one ``None`` argument. The new rules take no ``None``, so ``{'boolean': None}`` raises
   an exception; the rules of LIVR 2.0 and custom rules get ``None`` as before. ``{'iso_date': None}`` stays
   ``'iso_date'``, as LIVR 2.0 ignored the arguments of ``iso_date``.

INSTALL
=======
Install LIVR from PyPI using PIP::

    sudo pip install LIVR

CLASS METHODS
=============

Validator.Validator(livr, is_auto_trim)
---------------------------------------

Contructor creates validator objects.
livr - validations rules. Rules description is available here - https://github.com/koorchik/LIVR

is_auto_trim - asks validator to trim all values before validation. Output will be also trimmed.
    if is_auto_trim is undefined(or None) than default_auto_trim value will be used.


Validator.Validator.register_default_rules({"rule_name": rule_builder })
------------------------------------------------------------------------

rule_builder - is a function reference which will be called for building single rule validator.
::
    
    class MyRule(object):
        def __init__(self, *args):
            rule_builders = args[0]
            # rule_builders - are rules from original validator
            # to allow you create new validator with all supported rules
            # validator = Validator(livr)
            # validator.register_rules(rule_builders)
            # validator.prepare()

        def __call__(self, value, all_values, output_array):
            if not_valid:
                return "SOME_ERROR_CODE"
            else:
                # some usefull code

    Validator.Validator.register_default_rules( {"my_rule": MyRule} )

Then you can use "my_rule" for validation::
    
    {
        'name1': 'my_rule', # Call without parameters
        'name2': { 'my_rule': arg1 }, # Call with one parameter.
        'name3': { 'my_rule': [arg1] }, # Call with one parameter.
        'name4': { 'my_rule': [ arg1, arg2, arg3 ] } # Call with many parameters.
    }

Here is "max_number" implementation::
    
    class MaxNumber(object):
    def __init__(self, *args):
        self._max_number = float(args[1])

    def __call__(self, number, unuse, unuse_):
        # We do not validate empty fields. We have "required" rule for this purpose
        if number == None or number == '':
            return

        #return error message
        if float(number) > self._max_number:
            return 'TOO_HIGH'

    Validator.Validator.register_default_rules({ "max_number": MaxNumber })

All rules for the validator are equal. It does not distinguish "required", "list_of_different_objects" and "trim" rules. So, you can extend validator with any rules you like.

Validator.Validator.get_default_rules()
---------------------------------------
returns object containing all default rule_builders for the validator. You can register new rule or update existing one with "register_rules" method.

Validator.Validator.set_default_auto_trim(is_auto_trim)
-------------------------------------------------------
Enables or disables automatic trim for input data. If is on then every new validator instance will have auto trim option enabled


OBJECT METHODS
==============


validator.validate(input)
-------------------------
Validates user input. On success returns valid_data (contains only data that has described validation rules). On error return false.
::

    valida_data = validator.validate(input)

    if valida_data: 
        #use valida_data
    else:
        errors = validator.get_errors()


validator.get_errors()
----------------------
Returns errors object.
::

   {
        "field1": "ERROR_CODE",
        "field2": "ERROR_CODE",
        ...
    }

For example::
    
    {
        "country":  "NOT_ALLOWED_VALUE",
        "zip":      "NOT_POSITIVE_INTEGER",
        "street":   "REQUIRED",
        "building": "NOT_POSITIVE_INTEGER"
    }


validator.register_rules({"rule_name": rule_builder})
-----------------------------------------------------

rule_builder - is a function reference which will be called for building single rule validator.

See "Validator.Validator.register_default_rules" for rules examples.


validator.get_rules()
---------------------

returns object containing all rule_builders for the validator. You can register new rule or update existing one with "register_rules" method.


validator.register_aliased_rule(alias)
--------------------------------------

alias - is a composite validation rule.

See "Validator.Validator.register_aliased_rule" for rules examples.

AUTHOR
======
koorchik (Viktor Turskyi), asholok (Ihor Kolosha)

BUGS
====
Please report any bugs or feature requests to Github https://github.com/asholok/python-validator-livr

LICENSE AND COPYRIGHT
=====================

Copyright 2012 Viktor Turskyi.

This program is free software, you can redistribute it and/or modify it under the terms of the the Artistic License (2.0). You may obtain a copy of the full license at:

http://www.perlfoundation.org/artistic_license_2_0

Any use, modification, and distribution of the Standard or Modified Versions is governed by this Artistic License. By using, modifying or distributing the Package, you accept this license. Do not use, modify, or distribute the Package, if you do not accept this license.

If your Modified Version has been derived from a Modified Version made by someone other than you, you are nevertheless required to ensure that your Modified Version complies with the requirements of this license.

This license does not grant you the right to use any trademark, service mark, tradename, or logo of the Copyright Holder.

This license includes the non-exclusive, worldwide, free-of-charge patent license to make, have made, use, offer to sell, sell, import and otherwise transfer the Package with respect to any patent claims licensable by the Copyright Holder that are necessarily infringed by the Package. If you institute patent litigation (including a cross-claim or counterclaim) against any party alleging that the Package constitutes direct or contributory patent infringement, then this Artistic License to you shall terminate on the date that such litigation is filed.

Disclaimer of Warranty: THE PACKAGE IS PROVIDED BY THE COPYRIGHT HOLDER AND CONTRIBUTORS "AS IS' AND WITHOUT ANY EXPRESS OR IMPLIED WARRANTIES. THE IMPLIED WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, OR NON-INFRINGEMENT ARE DISCLAIMED TO THE EXTENT PERMITTED BY YOUR LOCAL LAW. UNLESS REQUIRED BY LAW, NO COPYRIGHT HOLDER OR CONTRIBUTOR WILL BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL DAMAGES ARISING IN ANY WAY OUT OF THE USE OF THE PACKAGE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.