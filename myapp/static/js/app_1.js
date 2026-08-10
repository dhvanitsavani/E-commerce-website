var stripe = Stripe("pk_test_51MshH6SJuXwPfjjrrgxJ5tubbOgYAhRrqNcd4RDUSq1peWpIMZrjhIiTncSUWO9u6byeDf4KxdZPkFD4hU55mVOg00aRL5RT8x");
var checkoutButton = document.getElementById("checkout-button");

console.log("demo");

checkoutButton.addEventListener('click', function() {
    console.log("clicked");

    fetch('/create-checkout-session/', {
    method: 'POST',
        headers:{
        'Accept': 'application/json',
        'X-Requested-With': 'XMLHttpRequest', //Necessary to work with request.is_ajax()

        },
        body: JSON.stringify({'post_data':'{{net_price}}'})
    })
    .then(function(response) {
        return response.json();
    })
    .then(function(session) {
        return stripe.redirectToCheckout({ sessionId: session.id });
    })
    .then(function(result) {
    // If `redirectToCheckout` fails due to a browser or network
    // error, you should display the localized error message to your
    // customer using `error.message`.
        if (result.error) {
        alert(result.error.message);
        }
    })
    .catch(function(error) {
        console.error('Error:', error);
    });
});