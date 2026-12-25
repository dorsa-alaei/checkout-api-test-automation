Feature: Checkout payment methods
  The checkout page shows the payment methods returned by the payment endpoint.
  The response must be valid and follow the business rules.

  Scenario: S1 Happy path
    Given a customer who can use all payment methods
    When the checkout page requests the payment methods
    Then the response passes all validation rules
    And the online, wallet and credit payment methods are selectable

  Scenario: S2 Credit payment is blocked
    Given a customer whose credit payment is blocked
    When the checkout page requests the payment methods
    Then the response passes all validation rules
    And the credit payment method is not selectable

  Scenario: S3 Insufficient credit
    Given a customer with an installment option that has no credit
    When the checkout page requests the payment methods
    Then the response passes all validation rules
    And the installment option "1 installment" is not eligible

  Scenario: S4 Inactive option
    Given a customer with an inactive installment option
    When the checkout page requests the payment methods
    Then the response passes all validation rules
    And the installment option "1 installment" is not eligible

  Scenario: S5 Several default options
    Given a customer with several default installment options
    When the checkout page requests the payment methods
    Then the response is rejected by rule R6

  Scenario: S6 Missing required field
    Given a customer whose payment method is missing a required field
    When the checkout page requests the payment methods
    Then the response is rejected by rule R1

  Scenario: S7 Wrong data types
    Given a customer whose payment method has wrong data types
    When the checkout page requests the payment methods
    Then the response is rejected by rule TYPES

  Scenario: S8a Payment service is down
    Given a customer for whom the payment service is down
    When the checkout page requests the payment methods
    Then the response is rejected by rule HTTP

  Scenario: S8b Failure status in the body
    Given a customer whose response has a failure status in the body
    When the checkout page requests the payment methods
    Then the response is rejected by rule STATUS

  Scenario: Extra R3 Wallet without source id
    Given a customer whose wallet has no source id
    When the checkout page requests the payment methods
    Then the response is rejected by rule R3

  Scenario: Extra R4 Clickable credit payment without options
    Given a customer whose clickable credit payment has no options
    When the checkout page requests the payment methods
    Then the response is rejected by rule R4

  Scenario: Extra R7 Lowercase price type
    Given a customer whose installment option has a lowercase price type
    When the checkout page requests the payment methods
    Then the response is rejected by rule R7

  Scenario: Extra R1 Payment methods is not a list
    Given a customer whose payment methods are not a list
    When the checkout page requests the payment methods
    Then the response is rejected by rule R1

  Scenario: Extra Option that is not an object
    Given a customer whose installment option is not an object
    When the checkout page requests the payment methods
    Then the response is rejected by rule OPTION

  Scenario: Extra Option without default flag
    Given a customer whose installment option has no default flag
    When the checkout page requests the payment methods
    Then the response is rejected by rule OPTION

  Scenario: Extra Option with wrong data type
    Given a customer whose installment option has a text value as active flag
    When the checkout page requests the payment methods
    Then the response is rejected by rule TYPES

  Scenario: Extra Method title is not a string
    Given a customer whose payment method title is a number
    When the checkout page requests the payment methods
    Then the response is rejected by rule TYPES