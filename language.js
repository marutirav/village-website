// Simple language switching
const translations = {
    en: {
        welcome: "Welcome to Village Management Dashboard",
        addMember: "Add Member",
        viewMembers: "View Members",
        media: "Media",
        logout: "Logout"
    },
    hi: {
        welcome: "ग्राम प्रबंधन डैशबोर्ड में आपका स्वागत है",
        addMember: "सदस्य जोड़ें",
        viewMembers: "सदस्य देखें",
        media: "मीडिया",
        logout: "लॉग आउट"
    },
    mr: {
        welcome: "गाव व्यवस्थापन डॅशबोर्डमध्ये आपले स्वागत",
        addMember: "सदस्य जोडा",
        viewMembers: "सदस्य पहा",
        media: "मीडिया",
        logout: "लॉग आउट"
    }
};

function changeLanguage(lang) {
    const trans = translations[lang];
    if (trans) {
        document.getElementById('welcome').textContent = trans.welcome;
        // Update nav links if needed
        // This is basic, for full implementation, add data attributes to elements
    }
}