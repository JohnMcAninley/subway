.pragma library

// Colours for each settings.style, from the MTA's designs and photos of its platform clocks.
var colors = {
    // The LCD clocks on the lettered lines
    classic: {
        background: "#ffffff",
        text: "#000000",
        separator: "#808080",
        arrivingBackground: "#000000",
        arrivingText: "#ffd200",
        statusBackground: "#000000",
        statusAccent: "#555555",
        statusText: "#ffffff",
    },
    // The newer clocks with a card per train, from the MTA's design. An arriving
    // train's card is inverted, as in photos.
    new: {
        background: "#000000",
        number: "#c8c8cc",
        card: "#2d2d33",
        text: "#ffffff",
        arrivingCard: "#e8eff8",
        arrivingText: "#14161c",
        alertBar: "#fcd116",
        alertCard: "#ffffff",
        alertText: "#000000",
        alertBadge: "#e3262b",
        allClear: "#2fb39a",
        upcomingBadge: "#2d7fd8",  // the badge on an upcoming alert's bullet, in the portrait screens' alerts  // the check mark by "No active alerts", in the portrait screens' alerts  // the "!" on a suspended route's bullet, in the portrait screens' alerts
        messageBackground: "#fcd116",
        messageText: "#000000",
    },
    // The LED signs on the numbered lines. Everything is green, bullets included,
    // whatever the route's colour; an arriving train's line turns red-orange, all but the bullet.
    led: {
        background: "#17170d",
        text: "#a8f000",
        arriving: "#ff5a1f",
    },
}
