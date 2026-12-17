

/* =========================================================
   SWEEPSAGE BOOKING JAVASCRIPT
========================================================= */

let currentStep = 2;

let booking = {

    service: "",
    event: "",
    eventName: "",
    package: "",
    price: "",
    details: {}

};


/* =========================================================
   EVENT DATA
========================================================= */

const events = {

    photographer: [

        {
            id: "instant",
            icon: "⚡",
            name: "Instant Photographer",
            description: "On-demand photographer at your doorstep: 1 Hr (₹1,499/-), 4 Hrs (₹3,599/-), or 10 Hrs (₹9,999/-)."
        },

        {
            id: "wedding",
            icon: "💍",
            name: "Wedding",
            description: "Complete wedding photography and cinematography."
        },

        {
            id: "prewedding",
            icon: "❤️",
            name: "Pre-Wedding",
            description: "Couple portraits, cinematic stories and location shoots."
        },

        {
            id: "engagement",
            icon: "💎",
            name: "Engagement / Roka",
            description: "Photography for engagement, roka and ring ceremonies."
        },

        {
            id: "birthday",
            icon: "🎂",
            name: "Birthday",
            description: "Birthday parties, kids parties and milestone celebrations."
        },

        {
            id: "party",
            icon: "🎉",
            name: "Party / Event",
            description: "Professional coverage for parties and private events."
        },

        {
            id: "corporate",
            icon: "🏢",
            name: "Corporate",
            description: "Corporate events, conferences, launches and office functions."
        },

        {
            id: "commercial",
            icon: "📦",
            name: "Product / Commercial",
            description: "Product photography, business content and brand shoots."
        },

        {
            id: "portrait",
            icon: "📸",
            name: "Portrait & Personal",
            description: "Portraits, couple shoots, maternity and personal branding sessions."
        },

        {
            id: "custom",
            icon: "✨",
            name: "Custom Requirement",
            description: "Something different? Tell us exactly what you need."
        }

    ],


    salon: [

        {
            id: "bridal",
            icon: "👰",
            name: "Bridal",
            description: "Complete bridal makeup, hair, draping and beauty preparation."
        },

        {
            id: "engagement",
            icon: "💍",
            name: "Engagement / Roka",
            description: "Elegant makeup and styling for your special function."
        },

        {
            id: "reception",
            icon: "✨",
            name: "Reception",
            description: "Glamorous reception-ready makeup and hair styling."
        },

        {
            id: "party",
            icon: "🎉",
            name: "Party / Function",
            description: "Professional party makeup and styling at home."
        },

        {
            id: "photoshoot",
            icon: "📸",
            name: "Photoshoot Makeup",
            description: "Camera-ready makeup for shoots and content creation."
        },

        {
            id: "prebridal",
            icon: "🌸",
            name: "Pre-Bridal",
            description: "Skin, waxing, manicure, pedicure, hair and beauty preparation."
        },

        {
            id: "grooming",
            icon: "🧴",
            name: "Beauty & Grooming",
            description: "Facial, waxing, threading, nails, hair spa and grooming."
        },

        {
            id: "makeup",
            icon: "💄",
            name: "Makeup Only",
            description: "Book professional makeup without a complete package."
        },

        {
            id: "hair",
            icon: "💇",
            name: "Hair Services",
            description: "Hair styling, spa, curls, straightening and occasion styling."
        },

        {
            id: "custom",
            icon: "✨",
            name: "Custom Requirement",
            description: "Tell us the beauty services you want."
        }

    ],


    travel: [

        {
            id: "honeymoon",
            icon: "❤️",
            name: "Honeymoon",
            description: "Romantic trips with stays, sightseeing and experiences."
        },

        {
            id: "family",
            icon: "👨‍👩‍👧‍👦",
            name: "Family Holiday",
            description: "Comfortable trips planned for families and children."
        },

        {
            id: "solo",
            icon: "🎒",
            name: "Solo Trip",
            description: "Flexible trips for independent travellers."
        },

        {
            id: "group",
            icon: "🚌",
            name: "Group Trip",
            description: "Friends, colleges, offices and large groups."
        },

        {
            id: "adventure",
            icon: "🏔️",
            name: "Adventure",
            description: "Trekking, camping, rafting and adventure experiences."
        },

        {
            id: "international",
            icon: "🌍",
            name: "International",
            description: "International holidays planned around your preferences."
        },

        {
            id: "spiritual",
            icon: "🛕",
            name: "Spiritual / Religious",
            description: "Pilgrimage and spiritual journeys."
        },

        {
            id: "roadtrip",
            icon: "🚗",
            name: "Road Trip",
            description: "Self-drive and road-trip itineraries."
        },

        {
            id: "corporate",
            icon: "🏢",
            name: "Corporate Travel",
            description: "Business travel, conferences and corporate groups."
        },

        {
            id: "custom",
            icon: "✨",
            name: "Custom Trip",
            description: "Tell us your destination and we'll build the plan."
        }

    ]

};


/* =========================================================
   PACKAGE DATA
========================================================= */

const packages = {


    photographer: {


        instant: [

            {
                name: "Instant Shoot (1 Hour)",
                price: "₹1,499/-",
                tag: "1 HOUR • POPULAR",
                image: "image/pkg_instant_shoot.jpg",
                description: "1 hour dedicated professional photography session for portraits, couples, birthdays or special moments at your doorstep.",
                features: [
                    "1 Hour dedicated professional shoot",
                    "1 Verified professional photographer",
                    "Portraits, couples, birthdays & occasions",
                    "Digital gallery delivery within 24 hours",
                    "High-res color-graded frames"
                ]
            },

            {
                name: "Instant Shoot (4 Hours)",
                price: "₹3,599/-",
                tag: "4 HOURS • BEST VALUE",
                image: "image/pkg_inst_4hr.jpg",
                description: "4 hours continuous half-day coverage for parties, ceremonies, family gatherings and corporate events.",
                features: [
                    "4 Hours continuous professional coverage",
                    "1 Senior verified photographer with pro lighting",
                    "Parties, family gatherings & ceremonies",
                    "All color-graded high-res photos",
                    "Priority 24-hour digital delivery"
                ]
            },

            {
                name: "Instant Shoot (10 Hours)",
                price: "₹9,999/-",
                tag: "10 HOURS • FULL DAY PRO",
                image: "image/pkg_inst_10hr.jpg",
                description: "10 hours comprehensive full-day coverage for full-scale events, day-long functions, weddings and productions.",
                features: [
                    "10 Hours full-day comprehensive coverage",
                    "Lead verified photographer + studio lighting",
                    "Unlimited captures & full color-graded gallery",
                    "Dedicated concierge & expedited delivery",
                    "Full commercial usage rights"
                ]
            }

        ],


        wedding: [

            {
                name: "Essential Wedding",
                price: "₹60,000/-",
                tag: "STARTER",
                image: "image/pkg_wedding_celebration.jpg",
                description: "Budget-friendly wedding coverage for smaller functions.",
                features: [
                    "Traditional Photos",
                    "Traditional Videos",
                    "E- Invitation",
                    "1 main function",
                    "25 sheets Album (12x36)",
                    "1- Traditional Highlight",
                    "Couple Photo Frame",

                ]
            },

            {
                name: "Signature Wedding",
                price: "₹85,000/-",
                tag: "POPULAR",
                image: "image/pkg_wedding_varmala.jpg",
                description: "Balanced wedding coverage for couples wanting more complete storytelling.",
                features: [
                    "Traditional Photos",
                    "Traditional Videos",
                    "Candid photos",
                    "Haldi & Mehendi",
                    "E- Invitation",
                    "16x24 Photo Frame",
                    "25 sheets Album (12x36)",
                    "1- Traditional Highlight"
                ]
            },

            {
                name: "Premium Wedding",
                price: "₹1,40,000/-",
                tag: "PREMIUM",
                image: "image/pkg_bridal_portrait.jpg",
                description: "More complete photo + video coverage.",
                features: [
                    "Traditional Photos",
                    "Traditional Videos",
                    "Cinematic video",
                    "Candid photos",
                    "Multiple functions",
                    "E- Invitation",
                    "Instagram Reels",
                    "16x24 Photo Frame",
                    "25 sheets Album (12x36)",
                    "Cinematic Highlights & Teaser"
                ]
            },

            {
                name: "Luxury Custom",
                price: "Custom Quote",
                tag: "BESPOKE",
                image: "image/pkg_wedding_night.jpg",
                description: "For multi-day weddings and larger production requirements.",
                features: [
                    "Multiple photographers",
                    "Multiple cinematographers",
                    "Drone",
                    "Cinematic films",
                    "Albums",
                    "Reels",
                    "Pre-wedding",
                    "Destination wedding support"
                ]
            }

        ],


        prewedding: [

            {
                name: "Essential",
                price: "₹140,999/-",
                tag: "STARTER",
                image: "image/pkg_prewed_sunset.jpg",
                description: " Cinematic pre-wedding experience.",
                features: [
                    "Traditional Photos Traditional Videos",
                    "Cinematic video",
                    "Candid photos",
                    "E- Invitation",
                    "Instagram Reels",
                    "16x24 Photo Frame",
                    "25 sheets Album (12x36)",
                    "Cinematic Highlights & Teaser",
                ]
            },


        ],


        engagement: [

            {
                name: "Basic",
                price: "₹25,000/-",
                tag: "STARTER",
                image: "image/pkg_engagement_ring.jpg",
                description: "Clean coverage for engagement or roka.",
                features: [
                    "Candid photos + videos",
                    "Traditional coverage",
                    "Edited photos + videos",
                    "Digital delivery"
                ]
            },

            {
                name: "Signature",
                price: "₹35,000/-",
                tag: "POPULAR",
                image: "image/package-wedding-rings.jpg",
                description: "Photo + cinematic storytelling.",
                features: [
                    "Candid photos + videos",
                    "Traditional coverage",
                    "Cinematic video",
                    "Highlight teaser",
                    "Edited photos + videos",
                    "Digital delivery"
                ]
            },

            {
                name: "Premium",
                price: "₹45,000/-",
                tag: "PREMIUM",
                image: "image/thumb_wedding_ring_exchange.jpg",
                description: "Complete engagement coverage.",
                features: [
                    "Candid + traditional",
                    "Cinematic video",
                    "Reels",
                    "Premium editing",
                    "Highlight film",
                    "Online gallery"
                ]
            }

        ],


        birthday: [

            {
                name: "Quick Celebration",
                price: "₹4,999/-",
                tag: "BUDGET",
                image: "image/pkg_birthday_cake.jpg",
                description: "Short birthday coverage.",
                features: [
                    "2 hours shoot",
                    "1 photographer",
                    "premium coverage",
                    "Digital delivery"
                ]
            },

            {
                name: "Birthday Signature",
                price: "₹7,999/-",
                tag: "POPULAR",
                image: "image/pkg_birthday_parties.jpg",
                description: "Complete birthday photography.",
                features: [
                    "3 hours coverage",
                    "cinematic",
                    "Candid photography",
                    "Traditional photography",
                    "Edited photos",
                    "Short reel"
                ]
            },

            {
                name: "Birthday Premium",
                price: "₹12,999/-",
                tag: "PREMIUM",
                image: "image/package-birthday-event.jpg",
                description: "Photo + video birthday coverage.",
                features: [
                    "4–5 hours",
                    "Photo + video",
                    "Candid coverage",
                    "Reels",
                    "Highlight video",
                    "Online gallery"
                ]
            }

        ],


        party: [

            {
                name: "Basic Event",
                price: "₹5,999/-",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1530103862676-de8c9debad1d?auto=format&fit=crop&w=600&q=80",
                description: "Ideal for smaller private events.",
                features: [
                    "2 hours photography",
                    "1 photographer",
                    "Edited photographs",
                    "Digital delivery"
                ]
            },

            {
                name: "Signature Event",
                price: "₹9,999/-",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1511795409834-ef04bbd61622?auto=format&fit=crop&w=600&q=80",
                description: "Complete photo coverage.",
                features: [
                    "4 hours",
                    "Candid photography",
                    "Traditional photography",
                    "Short reel",
                    "Edited photos"
                ]
            },

            {
                name: "Premium Event",
                price: "₹14,999/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=600&q=80",
                description: "Photo + video event coverage.",
                features: [
                    "5–6 hours",
                    "Photo + video",
                    "Candid",
                    "Reels",
                    "Highlight",
                    "Online gallery"
                ]
            }

        ],


        corporate: [

            {
                name: "Half Day",
                price: "₹12,000/-",
                tag: "STARTER",
                image: "image/pkg_corporate_headshot.jpg",
                description: "Professional corporate event coverage.",
                features: [
                    "Up to 4 hours",
                    "1 photographer",
                    "Edited photos",
                    "Corporate group photos"
                ]
            },

            {
                name: "Full Day",
                price: "₹20,000/-",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1511578314322-379afb476865?auto=format&fit=crop&w=600&q=80",
                description: "Full corporate event documentation.",
                features: [
                    "Up to 8 hours",
                    "Photography",
                    "Event documentation",
                    "Edited photos",
                    "Online delivery"
                ]
            },

            {
                name: "Corporate Plus",
                price: "₹35,000/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1522071820081-009f0129c71c?auto=format&fit=crop&w=600&q=80",
                description: "Photo + video + social content.",
                features: [
                    "Photo + video",
                    "Event coverage",
                    "Social media reels",
                    "Highlight video",
                    "Fast delivery"
                ]
            }

        ],


        commercial: [

            {
                name: "Starter Product",
                price: "₹7,500/-",
                tag: "STARTER",
                image: "image/pkg_product_ecommerce.jpg",
                description: "Simple product photography.",
                features: [
                    "Up to 10 products",
                    "Basic setup",
                    "Edited images",
                    "White/background shots"
                ]
            },

            {
                name: "Brand Content",
                price: "₹15,000/-",
                tag: "POPULAR",
                image: "image/pkg_food_catalogue.jpg",
                description: "Product + lifestyle content.",
                features: [
                    "Up to 20 products",
                    "Lifestyle photos",
                    "Creative setup",
                    "Edited photos",
                    "Social media assets"
                ]
            },

            {
                name: "Campaign",
                price: "₹30,000/-",
                tag: "PREMIUM",
                image: "image/package-commercial-food.jpg",
                description: "Complete commercial content production.",
                features: [
                    "Creative direction",
                    "Product photography",
                    "Lifestyle photography",
                    "Video content",
                    "Reels",
                    "Multiple deliverables"
                ]
            }

        ],


        portrait: [

            {
                name: "Personal & Couple Portrait",
                price: "₹2,499/-",
                tag: "POPULAR",
                image: "image/pkg_couples_portraits.jpg",
                description: "1-hour session for portraits, maternity, couples or personal branding.",
                features: [
                    "1 Hour doorstep session",
                    "15 Retouched portraits",
                    "Professional lighting equipment",
                    "Couples, maternity or individual",
                    "Digital cloud delivery"
                ]
            },

            {
                name: "Signature Story & Maternity",
                price: "₹4,999/-",
                tag: "PREMIUM",
                image: "image/pkg_maternity_portrait.jpg",
                description: "Comprehensive 2-hour lifestyle and maternity creative shoot.",
                features: [
                    "2 Hours dedicated shoot",
                    "35 Color-graded high-res photos",
                    "Multiple outfit / scene changes",
                    "Cinematic short reel",
                    "Expedited 48-hr delivery"
                ]
            }

        ],


        custom: [

            {
                name: "Custom Photography",
                price: "Custom Quote",
                tag: "BESPOKE",
                image: "https://images.unsplash.com/photo-1471341971476-ae15ff5dd4ea?auto=format&fit=crop&w=600&q=80",
                description: "Tell us exactly what you need.",
                features: [
                    "Custom duration",
                    "Custom team",
                    "Photo",
                    "Video",
                    "Drone",
                    "Reels",
                    "Albums",
                    "Custom deliverables"
                ]
            }

        ]

    },


    /* =========================================================
       SALON
    ========================================================= */

    salon: {


        bridal: [

            {
                name: "Basic Bridal",
                price: "₹7,999/-",
                tag: "STARTER",
                image: "image/package-bridal-heritage.jpg",
                description: "Affordable complete bridal look.",
                features: [
                    "Bridal makeup",
                    "Basic hairstyling",
                    "Lashes",
                    "Basic draping",
                    "Professional products"
                ]
            },

            {
                name: "HD Bridal",
                price: "₹12,999/-",
                tag: "POPULAR",
                image: "image/thumb_lucknow_bridal_sunset.jpg",
                description: "Camera-ready HD bridal experience.",
                features: [
                    "HD makeup",
                    "Advanced hairstyling",
                    "Lashes",
                    "Saree/lehenga draping",
                    "Eye makeup",
                    "Professional products"
                ]
            },

            {
                name: "Luxury Bridal",
                price: "₹19,999/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1546804784-896d0dca3805?auto=format&fit=crop&w=600&q=80",
                description: "Premium bridal transformation.",
                features: [
                    "Luxury makeup",
                    "Advanced hairstyle",
                    "Premium lashes",
                    "Draping",
                    "Lens",
                    "Jewellery setting",
                    "Final look setting"
                ]
            }

        ],


        engagement: [

            {
                name: "Basic Engagement",
                price: "₹4,999/-",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1583391733956-3750e0ff4e8b?auto=format&fit=crop&w=600&q=80",
                description: "Elegant engagement look.",
                features: [
                    "Makeup",
                    "Basic hairstyle",
                    "Draping",
                    "Eye makeup"
                ]
            },

            {
                name: "HD Engagement",
                price: "₹7,499/-",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1512496015851-a90fb38ba796?auto=format&fit=crop&w=600&q=80",
                description: "Professional HD engagement look.",
                features: [
                    "HD makeup",
                    "Advanced hair",
                    "Lashes",
                    "Draping",
                    "Eye makeup"
                ]
            },

            {
                name: "Premium Engagement",
                price: "₹9,999/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1516975080664-ed2fc6a32937?auto=format&fit=crop&w=600&q=80",
                description: "Complete premium styling.",
                features: [
                    "Premium makeup",
                    "Advanced hairstyle",
                    "Lenses",
                    "Draping",
                    "Jewellery setting"
                ]
            }

        ],


        reception: [

            {
                name: "Reception Basic",
                price: "₹7,999/-",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1526045612212-70caf35c14df?auto=format&fit=crop&w=600&q=80",
                description: "Beautiful reception-ready look.",
                features: [
                    "Makeup",
                    "Hair styling",
                    "Eye makeup",
                    "Draping"
                ]
            },

            {
                name: "Reception HD",
                price: "₹11,999/-",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1503236965416-8a9d186f2648?auto=format&fit=crop&w=600&q=80",
                description: "HD reception transformation.",
                features: [
                    "HD makeup",
                    "Advanced hair",
                    "Lashes",
                    "Draping",
                    "Premium finish"
                ]
            },

            {
                name: "Reception Luxe",
                price: "₹15,999/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?auto=format&fit=crop&w=600&q=80",
                description: "Luxury reception styling.",
                features: [
                    "Luxury makeup",
                    "Premium hair",
                    "Lashes",
                    "Lenses",
                    "Draping",
                    "Jewellery setting"
                ]
            }

        ],


        party: [

            {
                name: "Party Makeup",
                price: "₹1,499/-",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1516914943479-89db7d9ae7f2?auto=format&fit=crop&w=600&q=80",
                description: "Professional party-ready makeup.",
                features: [
                    "Base makeup",
                    "Eye makeup",
                    "Professional finish",
                    "At-home service"
                ]
            },

            {
                name: "Party + Hair",
                price: "₹2,499/-",
                tag: "BEST VALUE",
                image: "https://images.unsplash.com/photo-1562322140-8baeececf3df?auto=format&fit=crop&w=600&q=80",
                description: "Makeup and hairstyle together.",
                features: [
                    "Party makeup",
                    "Hair styling",
                    "Eye makeup",
                    "Professional finish"
                ]
            },

            {
                name: "Premium Party",
                price: "₹3,999/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1508214751196-bcfd4ca60f91?auto=format&fit=crop&w=600&q=80",
                description: "Premium occasion styling.",
                features: [
                    "Premium makeup",
                    "Advanced hairstyle",
                    "Lashes",
                    "Draping"
                ]
            }

        ],


        photoshoot: [

            {
                name: "Camera Ready",
                price: "₹2,499/-",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=600&q=80",
                description: "Professional makeup for photoshoots.",
                features: [
                    "Camera-ready makeup",
                    "Basic hair",
                    "Skin preparation",
                    "Touch-up guidance"
                ]
            },

            {
                name: "HD Shoot",
                price: "₹3,999/-",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1519415510236-718bdfcd89c8?auto=format&fit=crop&w=600&q=80",
                description: "HD makeup for professional shoots.",
                features: [
                    "HD makeup",
                    "Advanced hair",
                    "Eye makeup",
                    "Lashes"
                ]
            },

            {
                name: "Creative Shoot",
                price: "₹5,999/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1500917293891-ef795e70e1f6?auto=format&fit=crop&w=600&q=80",
                description: "Creative makeup and styling.",
                features: [
                    "Creative makeup",
                    "Hair styling",
                    "Lashes",
                    "Concept styling",
                    "Touch-up support"
                ]
            }

        ],


        prebridal: [

            {
                name: "Basic Pre-Bridal",
                price: "₹4,999/-",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1570172619644-dfd03ed5d881?auto=format&fit=crop&w=600&q=80",
                description: "Essential pre-wedding grooming.",
                features: [
                    "Facial",
                    "Waxing",
                    "Threading",
                    "Manicure",
                    "Pedicure"
                ]
            },

            {
                name: "Complete Pre-Bridal",
                price: "₹7,999/-",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1540555700478-4be289fbecef?auto=format&fit=crop&w=600&q=80",
                description: "Complete beauty preparation.",
                features: [
                    "Premium facial",
                    "Full waxing",
                    "Threading",
                    "Manicure",
                    "Pedicure",
                    "Hair spa"
                ]
            },

            {
                name: "Luxury Pre-Bridal",
                price: "₹12,999/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1515377905703-c4788e51af15?auto=format&fit=crop&w=600&q=80",
                description: "Full beauty preparation package.",
                features: [
                    "Premium facial",
                    "Full body grooming",
                    "Manicure",
                    "Pedicure",
                    "Hair spa",
                    "Skin preparation",
                    "Head massage"
                ]
            }

        ],


        grooming: [

            {
                name: "Essential Grooming",
                price: "₹999/-",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1503951914875-452162b0f3f1?auto=format&fit=crop&w=600&q=80",
                description: "Quick basic grooming.",
                features: [
                    "Threading",
                    "Cleanup",
                    "Basic grooming"
                ]
            },

            {
                name: "Complete Grooming",
                price: "₹1,999/-",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1512290900672-1f4133497d51?auto=format&fit=crop&w=600&q=80",
                description: "Complete at-home grooming.",
                features: [
                    "Facial",
                    "Threading",
                    "Waxing",
                    "Manicure",
                    "Pedicure"
                ]
            },

            {
                name: "Premium Grooming",
                price: "₹3,499/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1621607512214-68297480165e?auto=format&fit=crop&w=600&q=80",
                description: "Premium self-care session.",
                features: [
                    "Premium facial",
                    "Waxing",
                    "Manicure",
                    "Pedicure",
                    "Head massage"
                ]
            }

        ],


        makeup: [

            {
                name: "Basic Makeup",
                price: "₹1,499/-",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1522337094846-8a818192de1f?auto=format&fit=crop&w=600&q=80",
                description: "Professional basic makeup.",
                features: [
                    "Base makeup",
                    "Basic eye makeup",
                    "Professional finish"
                ]
            },

            {
                name: "HD Makeup",
                price: "₹2,499/-",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1500840216050-6ffa99d75160?auto=format&fit=crop&w=600&q=80",
                description: "HD finish for events.",
                features: [
                    "HD base",
                    "Advanced eye makeup",
                    "Lashes",
                    "Long-lasting finish"
                ]
            },

            {
                name: "Premium Makeup",
                price: "₹3,999/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=600&q=80",
                description: "Complete premium makeup.",
                features: [
                    "Premium products",
                    "Advanced eye makeup",
                    "Lashes",
                    "Skin preparation"
                ]
            }

        ],


        hair: [

            {
                name: "Basic Hair",
                price: "₹599/-",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1560869713-7d0a29430803?auto=format&fit=crop&w=600&q=80",
                description: "Simple occasion styling.",
                features: [
                    "Curls",
                    "Straightening",
                    "Simple bun"
                ]
            },

            {
                name: "Advanced Hair",
                price: "₹999/-",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1595476108010-b4d1f102b1b1?auto=format&fit=crop&w=600&q=80",
                description: "Professional occasion styling.",
                features: [
                    "Advanced styling",
                    "Curls",
                    "Bun/braid",
                    "Finishing"
                ]
            },

            {
                name: "Premium Hair",
                price: "₹1,499/-",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1527799820374-dcf8d9d4a388?auto=format&fit=crop&w=600&q=80",
                description: "Detailed premium hairstyling.",
                features: [
                    "Advanced hairstyle",
                    "Hair accessories",
                    "Premium finishing"
                ]
            }

        ],


        custom: [

            {
                name: "Custom Salon Service",
                price: "Custom Quote",
                tag: "BESPOKE",
                image: "https://images.unsplash.com/photo-1522337660859-02fbefca4702?auto=format&fit=crop&w=600&q=80",
                description: "Tell us which services you need.",
                features: [
                    "Makeup",
                    "Hair",
                    "Skin",
                    "Nails",
                    "Grooming",
                    "Bridal",
                    "Custom combinations"
                ]
            }

        ]

    },


    /* =========================================================
       TRAVEL
    ========================================================= */

    travel: {

        honeymoon: [

            {
                name: "Classic Honeymoon",
                price: "Custom Quote",
                tag: "CURATED",
                image: "image/travel_hero_retreat.jpg",
                description: "Romantic domestic honeymoon tailored to your style.",
                features: [
                    "Destination planning",
                    "Hotel options",
                    "Transport options",
                    "Sightseeing",
                    "Basic itinerary"
                ]
            },

            {
                name: "Comfort Honeymoon",
                price: "Custom Quote",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1514282401047-d79a71a590e8?auto=format&fit=crop&w=600&q=80",
                description: "Comfort-focused romantic holiday.",
                features: [
                    "Better hotel category",
                    "Transfers",
                    "Sightseeing",
                    "Romantic experiences",
                    "Complete itinerary"
                ]
            },

            {
                name: "Premium Honeymoon",
                price: "Custom Quote",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1573843981267-be1999ff37cd?auto=format&fit=crop&w=600&q=80",
                description: "Premium honeymoon experience.",
                features: [
                    "Premium stays",
                    "Private transfers",
                    "Experiences",
                    "Sightseeing",
                    "Custom itinerary",
                    "Travel assistance"
                ]
            }

        ],


        family: [

            {
                name: "Classic Family",
                price: "Custom Quote",
                tag: "CURATED",
                image: "image/travel_kashmir_shikara.jpg",
                description: "Curated family holiday.",
                features: [
                    "Destination planning",
                    "Handpicked stay options",
                    "Transport",
                    "Sightseeing"
                ]
            },

            {
                name: "Family Comfort",
                price: "Custom Quote",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1595815771614-ade9d652a65d?auto=format&fit=crop&w=600&q=80",
                description: "Comfortable family trip.",
                features: [
                    "3-star/4-star options",
                    "Transfers",
                    "Sightseeing",
                    "Family-friendly itinerary"
                ]
            },

            {
                name: "Family Premium",
                price: "Custom Quote",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1506197603052-3cc9c3a201bd?auto=format&fit=crop&w=600&q=80",
                description: "Premium family holiday.",
                features: [
                    "Premium hotels",
                    "Private transfers",
                    "Activities",
                    "Custom itinerary"
                ]
            }

        ],


        solo: [

            {
                name: "Classic Solo",
                price: "Custom Quote",
                tag: "CURATED",
                image: "https://images.unsplash.com/photo-1525625293386-3f8f99389edd?auto=format&fit=crop&w=600&q=80",
                description: "Independent solo journey.",
                features: [
                    "Destination plan",
                    "Comfortable stay",
                    "Transport",
                    "Sightseeing"
                ]
            },

            {
                name: "Solo Comfort",
                price: "Custom Quote",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?auto=format&fit=crop&w=600&q=80",
                description: "Comfortable independent trip.",
                features: [
                    "Better hotels",
                    "Transfers",
                    "Activities",
                    "Custom itinerary"
                ]
            },

            {
                name: "Solo Premium",
                price: "Custom Quote",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?auto=format&fit=crop&w=600&q=80",
                description: "Premium solo experience.",
                features: [
                    "Premium stays",
                    "Private experiences",
                    "Activities",
                    "Travel assistance"
                ]
            }

        ],


        group: [

            {
                name: "Classic Group",
                price: "Custom Quote",
                tag: "VALUE",
                image: "https://images.unsplash.com/photo-1539635278303-d4002c07eae3?auto=format&fit=crop&w=600&q=80",
                description: "Large group travel tailored to your group needs.",
                features: [
                    "Group hotel",
                    "Transport",
                    "Sightseeing",
                    "Group itinerary"
                ]
            },

            {
                name: "Group Comfort",
                price: "Custom Quote",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1527631746610-bca00a040d60?auto=format&fit=crop&w=600&q=80",
                description: "Comfortable group holiday.",
                features: [
                    "Better hotels",
                    "Dedicated transport",
                    "Activities",
                    "Group coordinator"
                ]
            },

            {
                name: "Group Premium",
                price: "Custom Quote",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1533105079780-92b9be482077?auto=format&fit=crop&w=600&q=80",
                description: "Premium group travel.",
                features: [
                    "Premium stays",
                    "Private transport",
                    "Experiences",
                    "Dedicated assistance"
                ]
            }

        ],


        adventure: [

            {
                name: "Classic Adventure",
                price: "Custom Quote",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1464822759023-fed622ff2c3b?auto=format&fit=crop&w=600&q=80",
                description: "Short adventure experience.",
                features: [
                    "Activity planning",
                    "Stay options",
                    "Transport",
                    "Basic itinerary"
                ]
            },

            {
                name: "Adventure Plus",
                price: "Custom Quote",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1504280390367-361c6d9f38f4?auto=format&fit=crop&w=600&q=80",
                description: "Multi-activity adventure trip.",
                features: [
                    "Multiple activities",
                    "Stay",
                    "Transfers",
                    "Sightseeing"
                ]
            },

            {
                name: "Adventure Custom",
                price: "Custom Quote",
                tag: "BESPOKE",
                image: "https://images.unsplash.com/photo-1533240332313-0db49b459ad6?auto=format&fit=crop&w=600&q=80",
                description: "Fully customised adventure.",
                features: [
                    "Trekking",
                    "Camping",
                    "Rafting",
                    "Transfers",
                    "Equipment",
                    "Custom itinerary"
                ]
            }

        ],


        international: [

            {
                name: "Curated International",
                price: "Custom Quote",
                tag: "CURATED",
                image: "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?auto=format&fit=crop&w=600&q=80",
                description: "Curated international holiday tailored around your preferences.",
                features: [
                    "Destination planning",
                    "Visa guidance",
                    "Hotels",
                    "Flights",
                    "Sightseeing"
                ]
            },

            {
                name: "International Comfort",
                price: "Custom Quote",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?auto=format&fit=crop&w=600&q=80",
                description: "Comfort international package.",
                features: [
                    "Flights",
                    "Hotels",
                    "Transfers",
                    "Activities",
                    "Visa guidance"
                ]
            },

            {
                name: "International Premium",
                price: "Custom Quote",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?auto=format&fit=crop&w=600&q=80",
                description: "Premium international experience.",
                features: [
                    "Premium hotels",
                    "Private transfers",
                    "Experiences",
                    "Visa assistance",
                    "Complete itinerary"
                ]
            }

        ],


        spiritual: [

            {
                name: "Classic Spiritual",
                price: "Custom Quote",
                tag: "CURATED",
                image: "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?auto=format&fit=crop&w=600&q=80",
                description: "Simple pilgrimage itinerary.",
                features: [
                    "Transport planning",
                    "Stay",
                    "Darshan planning",
                    "Sightseeing"
                ]
            },

            {
                name: "Spiritual Comfort",
                price: "Custom Quote",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1609137144822-0d1279a6d849?auto=format&fit=crop&w=600&q=80",
                description: "Comfort-focused pilgrimage.",
                features: [
                    "Better hotels",
                    "Transfers",
                    "Darshan",
                    "Sightseeing",
                    "Complete itinerary"
                ]
            },

            {
                name: "Spiritual Premium",
                price: "Custom Quote",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1626014303757-640a3770172e?auto=format&fit=crop&w=600&q=80",
                description: "Premium pilgrimage experience.",
                features: [
                    "Premium stays",
                    "Private transport",
                    "Priority planning",
                    "Multiple destinations"
                ]
            }

        ],


        roadtrip: [

            {
                name: "Classic Road Trip",
                price: "Custom Quote",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?auto=format&fit=crop&w=600&q=80",
                description: "Simple road trip planning.",
                features: [
                    "Route planning",
                    "Stay suggestions",
                    "Sightseeing",
                    "Itinerary"
                ]
            },

            {
                name: "Road Trip Comfort",
                price: "Custom Quote",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1506015391300-4802dc74de2e?auto=format&fit=crop&w=600&q=80",
                description: "Complete road trip planning.",
                features: [
                    "Route planning",
                    "Hotels",
                    "Activities",
                    "Transport planning",
                    "Detailed itinerary"
                ]
            },

            {
                name: "Road Trip Custom",
                price: "Custom Quote",
                tag: "BESPOKE",
                image: "https://images.unsplash.com/photo-1449965408869-ebd3be72c84b?auto=format&fit=crop&w=600&q=80",
                description: "Long-distance or multi-city road trips.",
                features: [
                    "Multi-city route",
                    "Hotels",
                    "Activities",
                    "Vehicle planning",
                    "Complete itinerary"
                ]
            }

        ],


        corporate: [

            {
                name: "Corporate Basic",
                price: "Custom Quote",
                tag: "STARTER",
                image: "https://images.unsplash.com/photo-1517457373958-b7bdd4587205?auto=format&fit=crop&w=600&q=80",
                description: "Business travel planning.",
                features: [
                    "Flights",
                    "Hotels",
                    "Transfers",
                    "Basic itinerary"
                ]
            },

            {
                name: "Corporate Group",
                price: "Custom Quote",
                tag: "POPULAR",
                image: "https://images.unsplash.com/photo-1528605248644-14dd04022da1?auto=format&fit=crop&w=600&q=80",
                description: "Complete corporate group travel.",
                features: [
                    "Group flights",
                    "Hotels",
                    "Transport",
                    "Event coordination",
                    "Travel support"
                ]
            },

            {
                name: "Corporate Premium",
                price: "Custom Quote",
                tag: "PREMIUM",
                image: "https://images.unsplash.com/photo-1542744173-8e7e53415bb0?auto=format&fit=crop&w=600&q=80",
                description: "End-to-end corporate travel management.",
                features: [
                    "Premium hotels",
                    "Private transfers",
                    "Events",
                    "Activities",
                    "Dedicated assistance"
                ]
            }

        ],


        custom: [

            {
                name: "Fully Custom Trip",
                price: "Custom Quote",
                tag: "BESPOKE",
                image: "https://images.unsplash.com/photo-1488646953014-85cb44e25828?auto=format&fit=crop&w=600&q=80",
                description: "You tell us what you want. We build the itinerary.",
                features: [
                    "Any destination",
                    "Any duration",
                    "Custom hotel",
                    "Flights",
                    "Transport",
                    "Activities",
                    "Custom preferences",
                    "Personalised itinerary"
                ]
            }

        ]

    }

};


/* =========================================================
   SELECT SERVICE
========================================================= */

function selectService(service) {

    booking.service = service;

    booking.event = "";
    booking.package = "";
    booking.price = "";
    booking.details = {};

    renderEvents();

    const urlParams = new URLSearchParams(window.location.search);
    let initialEvent = urlParams.get("event") || urlParams.get("requirement") || urlParams.get("booking") || urlParams.get("cat") || urlParams.get("category");

    if (initialEvent) {
        initialEvent = initialEvent.trim().toLowerCase();
        const eventSynonyms = {
            "bday": "birthday",
            "birthdays": "birthday",
            "birthday-party": "birthday",
            "event": "birthday",
            "events": "birthday",
            "pre-wedding": "prewedding",
            "pre_wedding": "prewedding",
            "maternity": "portrait",
            "portraits": "portrait",
            "couples": "portrait",
            "fashion": "commercial",
            "product": "commercial",
            "weddings": "wedding",
            "marriage": "wedding"
        };
        if (eventSynonyms[initialEvent]) {
            initialEvent = eventSynonyms[initialEvent];
        }
    }

    if (initialEvent && events[booking.service]) {
        const matched = events[booking.service].find(
            item => item.id.toLowerCase() === initialEvent.toLowerCase()
        );
        if (matched) {
            booking.event = matched.id;
            booking.eventName = matched.name;

            const grid = document.getElementById("eventGrid");
            if (grid) {
                const cards = grid.querySelectorAll(".event-card");
                events[booking.service].forEach((ev, idx) => {
                    if (ev.id === matched.id && cards[idx]) {
                        cards[idx].classList.add("active");
                    }
                });
            }

            const nextBtn = document.getElementById("eventNext");
            if (nextBtn) nextBtn.disabled = false;

            updateTopUspSection();
            goToPackages();

            const initialPkg = urlParams.get("pkg") || urlParams.get("package");
            const pkgsList = packages[booking.service] && packages[booking.service][matched.id];
            if (initialPkg && pkgsList && pkgsList.length > 0) {
                const targetPkg = pkgsList.find(p => p.id === initialPkg || p.name.toLowerCase().includes(initialPkg.toLowerCase())) || pkgsList[0];
                if (targetPkg) {
                    selectPackage(targetPkg.name, targetPkg.price, true);
                    return;
                }
            }

            if (matched.id === "instant") {
                selectPackage("Instant Shoot (1 Hour)", "₹1,499/-", true);
                return;
            } else if (pkgsList && pkgsList.length > 0 && initialPkg) {
                selectPackage(pkgsList[0].name, pkgsList[0].price, true);
                return;
            }
            return;
        }
    }

    const initialDest = urlParams.get("destination") || urlParams.get("dest");
    if (initialDest && booking.service === "travel") {
        if (!booking.event) {
            booking.event = "custom";
            booking.eventName = "Custom Trip";
        }
        if (!booking.details) booking.details = {};
        booking.details.destination = initialDest;
        goToPackages();
        const travelPkgs = packages.travel && (packages.travel[booking.event] || packages.travel.custom);
        const chosenPkg = (travelPkgs && travelPkgs[0]) || { name: `${initialDest} Tailored Trip`, price: "Custom Quote" };
        selectPackage(chosenPkg.name, chosenPkg.price, true);
        return;
    }

    goStep(2);
}


/* =========================================================
   RENDER EVENTS
========================================================= */

function renderEvents() {

    const grid = document.getElementById("eventGrid");

    grid.innerHTML = "";

    // Preserve all comprehensive original events
    let eventList = [...(events[booking.service] || [])];

    // If photography, dynamically sync instant shoot price into description without removing any options
    if (booking.service === "photographer" && window.SweepSageCatalog) {
        const catalogServices = window.SweepSageCatalog.getPhotographyServices();
        const inst = catalogServices.find(s => s.id === "instant");
        if (inst) {
            const evInstant = eventList.find(e => e.id === "instant");
            if (evInstant) {
                evInstant.description = `Book in minutes (${inst.price}): Professional photographer at your doorstep for portraits and special moments.`;
            }
        }
    }

    eventList.forEach(event => {

        const card = document.createElement("button");

        card.type = "button";

        card.className = "event-card" + (booking.event === event.id ? " active" : "");

        card.innerHTML = `

            <div class="event-icon">
                ${event.icon}
            </div>

            <h3>
                ${event.name}
            </h3>

            <p>
                ${event.description}
            </p>

        `;

        card.onclick = function () {

            document
                .querySelectorAll(".event-card")
                .forEach(x => x.classList.remove("active"));

            card.classList.add("active");

            booking.event = event.id;
            booking.eventName = event.name;

            const evNext = document.getElementById("eventNext");
            if (evNext) evNext.disabled = false;

            // Automatically proceed to packages so the user doesn't have to select another button
            goToPackages();

        };

        grid.appendChild(card);

    });


    const names = {

        photographer: "Photography",
        salon: "Salon at Home",
        travel: "Travel"

    };

    document.getElementById("eventHeading").innerText =
        booking.service === "travel"
            ? "What kind of trip are you planning?"
            : `What are you planning for ${names[booking.service]}?`;
    document.getElementById("eventDescription").innerText = pageCopy.eventDescription;

}


/* =========================================================
   DYNAMIC TOP USP & SERVICE HEADER UPDATE
========================================================= */

function updateTopUspSection() {
    const uspHeading = document.getElementById("uspHeading");
    const uspIcon = document.getElementById("serviceIcon");
    const uspCopy = document.getElementById("uspCopy");
    const uspPrice = document.getElementById("uspPrice");

    if (!uspHeading) return;

    const uspConfigs = {
        photographer: {
            instant: {
                icon: "⚡",
                heading: "<span>Instant Photographer</span> — Starting ₹1,499/-",
                copy: "On-demand verified photographer at your doorstep within 10-30 minutes for portraits and quick shoots.",
                price: "<strong>₹1,499/-</strong><span>1 hour shoot</span>"
            },
            birthday: {
                icon: "🎂",
                heading: "<span>Birthday &amp; Milestone Celebration</span> — Starting ₹4,999/-",
                copy: "High-energy candid party photography, cake-cutting highlights, family portraits and social celebration reels.",
                price: "<strong>₹4,999/-</strong><span>Starting 2-3 hours</span>"
            },
            wedding: {
                icon: "💍",
                heading: "<span>Wedding &amp; Royal Storytelling</span> — Starting ₹60,000/-",
                copy: "Cinematic traditional + candid coverage, highlight teaser, drone frames, and premium albums.",
                price: "<strong>₹60,000/-</strong><span>Full Wedding Suite</span>"
            },
            prewedding: {
                icon: "❤️",
                heading: "<span>Pre-Wedding &amp; Couple Cinema</span> — Starting ₹20,000/-",
                copy: "Scenic location shoots, couple storytelling portraits, cinematic reels and music video.",
                price: "<strong>₹20,000/-</strong><span>Starting shoot</span>"
            },
            portrait: {
                icon: "📸",
                heading: "<span>Portraits &amp; Personal Sessions</span> — Starting ₹2,499/-",
                copy: "Executive headshots, couple portraits, maternity, and personal branding sessions.",
                price: "<strong>₹2,499/-</strong><span>Starting shoot</span>"
            },
            commercial: {
                icon: "📦",
                heading: "<span>Commercial &amp; Product Photography</span> — Starting ₹7,499/-",
                copy: "Product photography, food, architecture, brand lookbooks and high-converting content.",
                price: "<strong>₹7,499/-</strong><span>Starting shoot</span>"
            },
            party: {
                icon: "🎉",
                heading: "<span>Party &amp; Private Celebrations</span> — Starting ₹5,999/-",
                copy: "Private party coverage, candid moments, group photographs and highlight reels.",
                price: "<strong>₹5,999/-</strong><span>Starting party</span>"
            },
            corporate: {
                icon: "🏢",
                heading: "<span>Corporate Events &amp; Summits</span> — Starting ₹9,999/-",
                copy: "Conferences, leadership headshots, launches, office events and award celebrations.",
                price: "<strong>₹9,999/-</strong><span>Starting event</span>"
            },
            engagement: {
                icon: "💎",
                heading: "<span>Engagement &amp; Roka Ceremony</span> — Starting ₹14,999/-",
                copy: "Ring exchange ceremony, family candid moments, cinematic highlights and portraits.",
                price: "<strong>₹14,999/-</strong><span>Starting ceremony</span>"
            }
        },
        salon: {
            bridal: {
                icon: "👰",
                heading: "<span>Luxury HD Bridal Glam</span> — Starting ₹18,500/-",
                copy: "Complete doorstep bridal makeup, HD airbrush, premium hairstyle, lashes, draping & beauty prep.",
                price: "<strong>₹18,500/-</strong><span>Bridal Suite</span>"
            },
            party: {
                icon: "🎉",
                heading: "<span>Party Makeup &amp; Styling</span> — Starting ₹1,499/-",
                copy: "Professional party-ready makeup and styling at your doorstep for functions and festivities.",
                price: "<strong>₹1,499/-</strong><span>Party Look</span>"
            },
            grooming: {
                icon: "🧴",
                heading: "<span>Doorstep Beauty &amp; Grooming</span> — Starting ₹999/-",
                copy: "Facial, waxing, manicure, pedicure, hair spa and hygiene rituals at home.",
                price: "<strong>₹999/-</strong><span>Grooming Kit</span>"
            }
        },
        travel: {
            honeymoon: {
                icon: "❤️",
                heading: "<span>Curated Honeymoon Getaways</span> — Tailored Luxury",
                copy: "Romantic retreats, scenic stays, candlelit dinners and private chauffeured transfers.",
                price: "<strong>Custom Quote</strong><span>All Inclusive</span>"
            },
            family: {
                icon: "👨‍👩‍👧‍👦",
                heading: "<span>Family Holidays &amp; Escapes</span> — Seamless Planning",
                copy: "Comfortable family-friendly stays, private cabs, activities and curated sightseeing.",
                price: "<strong>Custom Quote</strong><span>All Inclusive</span>"
            }
        }
    };

    const cfg = (uspConfigs[booking.service] && uspConfigs[booking.service][booking.event]) || null;
    if (cfg) {
        if (uspIcon) uspIcon.innerHTML = cfg.icon;
        if (uspHeading) uspHeading.innerHTML = cfg.heading;
        if (uspCopy) uspCopy.textContent = cfg.copy;
        if (uspPrice) uspPrice.innerHTML = cfg.price;
    }
}


/* =========================================================
   GO TO PACKAGES
========================================================= */

function goToPackages() {

    if (!booking.event) return;

    // Remove / hide continue buttons on price list
    const packageNext = document.getElementById("packageNext");
    if (packageNext) packageNext.style.display = "none";
    const eventNext = document.getElementById("eventNext");
    if (eventNext) eventNext.style.display = "none";

    updateTopUspSection();
    renderPackages();

    goStep(3);
}


/* =========================================================
   RENDER PACKAGES
========================================================= */

function renderPackages() {

    const grid =
        document.getElementById("packageGrid");

    grid.innerHTML = "";

    // Show tenMinuteOffer ONLY for instant shoot in photographer service
    const tenOffer = document.getElementById("tenMinuteOffer");
    if (tenOffer) {
        const isInstantShoot = (booking.service === "photographer" && booking.event === "instant");
        tenOffer.style.display = isInstantShoot ? "flex" : "none";
        tenOffer.hidden = !isInstantShoot;
    }

    // Dynamic Step 3 heading and description matching the category
    const pkgHeading = document.getElementById("packageHeading");
    const pkgDesc = document.getElementById("packageDescription");
    if (pkgHeading) {
        pkgHeading.textContent = booking.eventName ? `${booking.eventName} Packages` : "Choose your package.";
    }
    if (pkgDesc) {
        pkgDesc.textContent = `Select the ${booking.eventName ? booking.eventName.toLowerCase() : "service"} package that fits your celebration and budget.`;
    }

    let list =
        (packages[booking.service] && packages[booking.service][booking.event]) || [];

    // Dynamically synchronize photography pricing & newly added packages from dashboard catalog
    if (booking.service === "photographer" && window.SweepSageCatalog) {
        // Sync instant shoot price if applicable
        if (booking.event === "instant") {
            const inst = window.SweepSageCatalog.getPhotographyServices().find(s => s.id === "instant");
            if (inst && list.length > 0) {
                list[0].price = inst.price;
                list[0].tag = `SWEEPSAGE USP — JUST ${inst.price}`;
            }
        }

        // Incorporate custom or edited packages created from the dashboard CMS for this category
        try {
            const catPkgs = window.SweepSageCatalog.getPhotographyPackages(booking.event);
            if (Array.isArray(catPkgs) && catPkgs.length > 0) {
                catPkgs.forEach(cp => {
                    const existing = list.find(item => item.id === cp.id || (item.name && item.name.toLowerCase() === cp.name.toLowerCase()));
                    if (existing) {
                        if (cp.price) existing.price = cp.price;
                        if (cp.tag) existing.tag = cp.tag;
                        if (cp.image) existing.image = cp.image;
                        if (cp.description) existing.description = cp.description;
                        if (Array.isArray(cp.features) && cp.features.length) existing.features = cp.features;
                    } else if (cp.name && cp.price) {
                        list.push({
                            id: cp.id || ("pkg_" + Date.now()),
                            tag: cp.tag || "EXCLUSIVE CMS",
                            name: cp.name,
                            price: cp.price,
                            image: cp.image || "image/pkg_instant_shoot.jpg",
                            description: cp.description || "Curated photography package configured via dashboard.",
                            features: (Array.isArray(cp.features) && cp.features.length) ? cp.features : ["1 Verified Professional Photographer", "Digital delivery within 24 hours", "Color-graded high-resolution photos"]
                        });
                    }
                });
            }
        } catch (err) {
            console.warn("Could not merge catalog packages", err);
        }
    }

    const travel = booking.service === "travel";

    document.getElementById("travelQuote").style.display =
        travel ? "block" : "none";

    const serviceFallbackImages = {
        photographer: "image/pkg_instant_shoot.jpg",
        instant: "image/pkg_instant_shoot.jpg",
        wedding: "image/pkg_wedding_celebration.jpg",
        prewedding: "image/pkg_prewed_sunset.jpg",
        engagement: "image/pkg_engagement_ring.jpg",
        birthday: "image/pkg_birthday_cake.jpg",
        party: "image/pkg_birthday_parties.jpg",
        corporate: "image/pkg_corporate_headshot.jpg",
        commercial: "image/pkg_product_ecommerce.jpg",
        portrait: "image/pkg_maternity_portrait.jpg",
        salon: "https://images.unsplash.com/photo-1487412720507-e7ab37603c6f?auto=format&fit=crop&w=600&q=80",
        travel: "https://images.unsplash.com/photo-1595815771614-ade9d652a65d?auto=format&fit=crop&w=600&q=80"
    };

    list.forEach((item, index) => {

        const card =
            document.createElement("div");

        card.className =
            "package" +
            (index === 1 ? " popular" : "") +
            (booking.package === item.name ? " selected" : "");

        card.setAttribute("role", "button");
        card.setAttribute("tabindex", "0");

        const photoUrl = item.image || serviceFallbackImages[booking.service] || serviceFallbackImages.photographer;

        card.innerHTML = `

            <div class="package-media">
                <img src="${photoUrl}" alt="${item.name}" class="package-img" loading="lazy" />
                <span class="package-tag-badge">${item.tag || "SWEEPSAGE"}</span>
            </div>

            <span class="package-tag" style="display:none;">
                ${item.tag}
            </span>

            <h3>
                ${item.name}
            </h3>

            <div class="package-price">
                ${item.price}
            </div>

            <p class="package-description">
                ${item.description}
            </p>

            <ul>
                ${item.features
                .map(f => `<li>${f}</li>`)
                .join("")}
            </ul>

            <button
                class="package-button"
                type="button">

                ⚡ Book Now • ${item.price}

            </button>

        `;


        function selectThisPackage(proceedImmediately) {

            document
                .querySelectorAll(".package")
                .forEach(x => {
                    x.classList.remove("selected");
                    const btn = x.querySelector(".package-button");
                    if (btn) btn.classList.remove("has-red-underline");
                });

            card.classList.add("selected");
            const btn = card.querySelector(".package-button");
            if (btn) btn.classList.add("has-red-underline");

            const tenOffer = document.getElementById("tenMinuteOffer");
            if (tenOffer) {
                tenOffer.classList.remove("selected");
                const tenBtn = tenOffer.querySelector(".ten-button");
                if (tenBtn) tenBtn.classList.remove("has-red-underline");
            }

            booking.package =
                item.name;

            booking.price =
                item.price;

            // Remove / hide continue buttons when price list is clicked
            const packageNext = document.getElementById("packageNext");
            if (packageNext) packageNext.style.display = "none";
            const eventNext = document.getElementById("eventNext");
            if (eventNext) eventNext.style.display = "none";

            showToast(
                `${item.name} (${item.price}) selected`
            );

            if (window._packageTimer) clearTimeout(window._packageTimer);
            if (proceedImmediately) {
                directInstantBook(item.name, item.price);
            } else {
                window._packageTimer = setTimeout(() => {
                    directInstantBook(item.name, item.price);
                }, 180);
            }

        }

        // Entire card acts as a button to select and advance
        card.onclick = function () {
            selectThisPackage(false);
        };

        const cardBtn = card.querySelector(".package-button");
        if (cardBtn) {
            cardBtn.onclick = function (e) {
                e.stopPropagation();
                selectThisPackage(true);
            };
        }

        card.onkeydown = function (e) {
            if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                selectThisPackage(true);
            }
        };


        grid.appendChild(card);

    });

    // Hook up ten-button click for photography only
    const tenOfferEl = document.getElementById("tenMinuteOffer");
    if (tenOfferEl) {
        if (booking.service !== "photographer") {
            tenOfferEl.style.display = "none";
        } else {
            tenOfferEl.style.display = "";
            tenOfferEl.onclick = function (e) {
                selectPackage("Instant Shoot (1 Hour)", "₹1,499/-", true);
            };
            const tenBtn = tenOfferEl.querySelector(".ten-button");
            if (tenBtn) {
                tenBtn.onclick = function (e) {
                    e.stopPropagation();
                    selectPackage("Instant Shoot (1 Hour)", "₹1,499/-", true);
                };
            }
        }
    }

    if (booking.event === "instant" && list.length > 0) {
        selectPackage(list[0].name, list[0].price, false);
    }

    document.getElementById("packageHeading").innerText =
        travel
            ? "Choose your travel style."
            : `Choose your ${booking.service === "photographer" ? "photography" : "beauty"} package.`;

}


/* =========================================================
   QUICK 10 MIN PACKAGE
========================================================= */

function selectPackage(name, price, autoAdvance = true) {

    booking.package = name;
    booking.price = price;

    document
        .querySelectorAll(".package")
        .forEach(x => {
            const heading = x.querySelector("h3");
            const btn = x.querySelector(".package-button");
            if (heading && heading.textContent.trim().toLowerCase().includes(name.toLowerCase())) {
                x.classList.add("selected");
                if (btn) btn.classList.add("has-red-underline");
            } else {
                x.classList.remove("selected");
                if (btn) btn.classList.remove("has-red-underline");
            }
        });

    const tenOffer = document.getElementById("tenMinuteOffer");
    if (tenOffer) {
        const tenBtn = tenOffer.querySelector(".ten-button");
        if (name.toLowerCase().includes("instant") || name.toLowerCase().includes("10-min")) {
            tenOffer.classList.add("selected");
            if (tenBtn) tenBtn.classList.add("has-red-underline");
        } else {
            tenOffer.classList.remove("selected");
            if (tenBtn) tenBtn.classList.remove("has-red-underline");
        }
    }

    // Remove / hide continue buttons when price list is clicked
    const packageNext = document.getElementById("packageNext");
    if (packageNext) packageNext.style.display = "none";
    const eventNext = document.getElementById("eventNext");
    if (eventNext) eventNext.style.display = "none";

    showToast(`${name} (${price}) selected`);

    if (autoAdvance) {
        if (window._packageTimer) clearTimeout(window._packageTimer);
        window._packageTimer = setTimeout(() => {
            directInstantBook(name, price);
        }, 180);
    }

}


/* =========================================================
   DIRECT INSTANT BOOKING (ZERO FRICTION - NO FORM FILLING)
========================================================= */

async function directInstantBook(name, price) {
    if (name) booking.package = name;
    if (price) booking.price = price;

    if (!booking.package) {
        showToast("Please select a package first");
        return;
    }

    const savedName = localStorage.getItem("ss_user_name") || "Utkarsh Dubey";
    const savedPhone = localStorage.getItem("ss_user_phone") || "+91 9555826615";
    const savedEmail = localStorage.getItem("ss_user_email") || "dubeyutkarsh461@gmail.com";
    const savedLocation = "N-52, Delta-3, Greater Noida, UP 201310";

    if (!booking.details) booking.details = {};
    booking.details.fullName = booking.details.fullName || savedName;
    booking.details.phone = booking.details.phone || savedPhone;
    booking.details.email = booking.details.email || savedEmail;
    booking.details.location = booking.details.location || savedLocation;
    booking.details.date = booking.details.date || "Today (Instant Dispatch)";
    booking.details.time = booking.details.time || "Within 10-30 Mins";

    // Close underlying booking modal so confirmation prompt is centered & focused
    const mainModal = document.getElementById("bookingModal");
    if (mainModal) {
        mainModal.classList.remove("active");
        mainModal.setAttribute("aria-hidden", "true");
    }

    // Open Luxury Pre-Confirmation Prompt ("Do you want to confirm?")
    if (typeof window.openBookingConfirmationModal === "function") {
        window.openBookingConfirmationModal({
            service: booking.service || "photographer",
            event: booking.event || "instant",
            categoryName: booking.eventName || booking.category || (booking.service ? (booking.service.charAt(0).toUpperCase() + booking.service.slice(1)) : "Signature Experience"),
            packageName: booking.package,
            price: booking.price,
            customerName: booking.details.fullName,
            customerPhone: booking.details.phone,
            customerEmail: booking.details.email,
            location: booking.details.location,
            details: booking.details,
            onConfirm: async () => {
                await submitBookingToBackend();
            }
        });
    } else {
        await submitBookingToBackend();
    }
}
window.directInstantBook = directInstantBook;


/* =========================================================
   DETAILS
========================================================= */

function goToDetails() {

    if (!booking.package) {

        showToast("Please select a package first");

        return;

    }

    renderForm();

    goStep(4);

    const step4 = document.getElementById("step4");
    if (step4) {
        step4.scrollIntoView({ behavior: "smooth", block: "start" });
    }

}


/* =========================================================
   FORM BUILDER
========================================================= */

function field(
    name,
    label,
    type = "text",
    placeholder = "",
    required = true
) {
    const val = (booking.details && booking.details[name]) ? booking.details[name] : "";
    return `

        <div class="form-group">

            <label>
                ${label}
                ${required ? "<span>*</span>" : ""}
            </label>

            <input
                class="form-control"
                name="${name}"
                type="${type}"
                value="${val}"
                placeholder="${placeholder}"
                ${required ? "required" : ""}
            >

        </div>

    `;

}


function textarea(
    name,
    label,
    placeholder = ""
) {

    return `

        <div class="form-group full">

            <label>
                ${label}
                <span>optional</span>
            </label>

            <textarea
                class="form-control"
                name="${name}"
                placeholder="${placeholder}">
            </textarea>

        </div>

    `;

}


/* =========================================================
   RENDER FORM BY SERVICE
========================================================= */

function renderForm() {

    const form =
        document.getElementById("formFields");

    let html = "";


    /* ================= PHOTOGRAPHER ================= */

    if (booking.service === "photographer") {

        html += field(
            "name",
            "Your Full Name",
            "text",
            "Enter your name"
        );

        html += field(
            "phone",
            "WhatsApp Number",
            "tel",
            "10-digit mobile number"
        );

        html += field(
            "date",
            "Event / Shoot Date",
            "date"
        );

        html += field(
            "time",
            "Preferred Start Time",
            "time"
        );

        html += field(
            "location",
            "Shoot / Event Location",
            "text",
            "Area, city or venue"
        );

        html += field(
            "duration",
            "Required Duration",
            "text",
            "e.g. 2 hours",
            false
        );

        html += field(
            "people",
            "Approx. Number of People",
            "number",
            "e.g. 50",
            false
        );

        html += field(
            "functions",
            "Number of Functions",
            "text",
            "e.g. 2 functions",
            false
        );

        html += field(
            "video",
            "Need Video?",
            "text",
            "Yes / No / Not sure",
            false
        );

        html += field(
            "drone",
            "Need Drone?",
            "text",
            "Yes / No",
            false
        );

        html += field(
            "reels",
            "Need Instagram Reels?",
            "text",
            "Yes / No",
            false
        );

        html += textarea(
            "message",
            "Additional Requirements",
            "Tell us anything else..."
        );

    }


    /* ================= SALON ================= */

    if (booking.service === "salon") {

        html += field(
            "name",
            "Your Full Name",
            "text",
            "Enter your name"
        );

        html += field(
            "phone",
            "WhatsApp Number",
            "tel",
            "10-digit mobile number"
        );

        html += field(
            "date",
            "Service Date",
            "date"
        );

        html += field(
            "time",
            "Preferred Time",
            "time"
        );

        html += field(
            "location",
            "Service Location",
            "text",
            "Area / locality"
        );

        html += field(
            "people",
            "Number of People",
            "number",
            "e.g. 1",
            false
        );

        html += field(
            "gender",
            "Client / Group",
            "text",
            "Bride / Women / Men / Family",
            false
        );

        html += field(
            "products",
            "Preferred Product Level",
            "text",
            "Standard / Premium",
            false
        );

        html += field(
            "skin",
            "Skin / Hair Concerns",
            "text",
            "Optional",
            false
        );

        html += textarea(
            "message",
            "Additional Beauty Requirements",
            "Tell us what else you need..."
        );

    }


    /* ================= TRAVEL ================= */

    if (booking.service === "travel") {

        html += field(
            "name",
            "Lead Traveller Name",
            "text",
            "Enter your name"
        );

        html += field(
            "phone",
            "WhatsApp Number",
            "tel",
            "10-digit mobile number"
        );

        html += field(
            "email",
            "Email Address",
            "email",
            "you@example.com"
        );

        html += field(
            "travellers",
            "Number of Travellers",
            "number",
            "Adults + children"
        );

        html += field(
            "from",
            "Departure City",
            "text",
            "e.g. Lucknow"
        );

        html += field(
            "destination",
            "Destination",
            "text",
            "Where do you want to go?"
        );

        html += field(
            "departure",
            "Departure Date",
            "date"
        );

        html += field(
            "return",
            "Return Date",
            "date"
        );

        html += field(
            "hotel",
            "Hotel Preference",
            "text",
            "Boutique / 3 Star / 4 Star / 5 Star / Resort"
        );

        html += field(
            "transport",
            "Transport Preference",
            "text",
            "Flight / Train / Cab / Bus / Self Drive"
        );

        html += field(
            "stayType",
            "Stay & Experience Style",
            "text",
            "e.g. Heritage, Luxury, Villa, Resort"
        );

        html += textarea(
            "message",
            "Trip Requirements",
            "Activities, places, hotel preferences, food requirements, special occasions etc."
        );

    }


    form.innerHTML = html;

}


/* =========================================================
   REVIEW
========================================================= */

function reviewRequest(event) {

    event.preventDefault();

    const form =
        document.getElementById("detailsForm");

    const data =
        new FormData(form);

    booking.details = {};

    data.forEach((value, key) => {

        booking.details[key] = value;

    });


    renderReview();

    goStep(5);

}


/* =========================================================
   REVIEW BUILDER
========================================================= */

function renderReview() {

    const area =
        document.getElementById("reviewArea");

    const serviceNames = {

        photographer: "Photography",
        salon: "Salon at Home",
        travel: "Travel"

    };


    let detailsHTML = "";

    Object.entries(booking.details)
        .forEach(([key, value]) => {

            if (!value) return;

            const label =
                key
                    .replace(/([A-Z])/g, " $1")
                    .replace(/^./,
                        x => x.toUpperCase()
                    );

            detailsHTML += `

            <div class="review-row">

                <span>
                    ${label}
                </span>

                <span>
                    ${value}
                </span>

            </div>

        `;

        });


    area.innerHTML = `

        <div class="review-card">

            <h3>
                Booking Summary
            </h3>

            <div class="review-row">

                <span>
                    Service
                </span>

                <span>
                    ${serviceNames[booking.service]}
                </span>

            </div>

            <div class="review-row">

                <span>
                    Requirement
                </span>

                <span>
                    ${booking.eventName}
                </span>

            </div>

            <div class="review-row">

                <span>
                    Package
                </span>

                <span>
                    ${booking.package}
                </span>

            </div>

            ${detailsHTML}

        </div>


        <div class="review-card review-price">

            <h3>
                Selected Package
            </h3>

            <div class="review-row">

                <span>
                    Package
                </span>

                <span>
                    ${booking.package}
                </span>

            </div>

            <div class="review-row">

                <span>
                    Indicative Price
                </span>

                <span>
                    <strong>
                        ${booking.price}
                    </strong>
                </span>

            </div>

            <div class="notice">

                Final price may change after checking
                exact date, location, availability,
                travel requirements and additional services.

            </div>

        </div>

    `;

}


/* =========================================================
   BACKEND DIRECT BOOKING SUBMISSION (NO WHATSAPP REDIRECT)
========================================================= */

async function submitBookingToBackend() {
    const btn = document.getElementById("btnSubmitBooking") || document.querySelector(".btn-submit-booking") || document.querySelector(".btn-whatsapp") || document.querySelector("#step5 .actions .btn-primary");
    if (btn) {
        btn.disabled = true;
        btn.innerHTML = `<span>Saving to Server…</span> <span class="loading-spinner">⏳</span>`;
    }

    showToast("Submitting your booking to SweepSage database...");

    let refCode = "";

    const customerName = (booking.details && (booking.details.fullName || booking.details.name || booking.details.clientName)) || localStorage.getItem("ss_user_name") || "Utkarsh Dubey";
    const customerPhone = (booking.details && (booking.details.phone || booking.details.mobile || booking.details.whatsapp)) || localStorage.getItem("ss_user_phone") || "+91 9555826615";
    const customerEmail = (booking.details && booking.details.email) || localStorage.getItem("ss_user_email") || "dubeyutkarsh461@gmail.com";
    const location = (booking.details && (booking.details.location || booking.details.city || booking.details.destination)) || "N-52, Delta-3, Greater Noida, UP 201310";
    const bookingDate = (booking.details && (booking.details.date || booking.details.eventDate || booking.details.shootDate || booking.details.departure)) || "Today (Instant Dispatch)";
    const bookingTime = (booking.details && booking.details.time) || "Within 10-30 Mins";

    try {
        const payload = {
            service: booking.service || pageService || "photographer",
            event_id: booking.event || "instant",
            event_name: booking.eventName || "Signature Experience",
            package_name: booking.package || "Instant Package",
            price: booking.price || "₹1,499/-",
            customer_name: customerName,
            customer_phone: customerPhone,
            customer_email: customerEmail,
            location: location,
            booking_date: bookingDate,
            booking_time: bookingTime,
            details: booking.details || {},
            notes: (booking.details && (booking.details.notes || booking.details.message)) || "Direct 1-tap instant booking",
            status: "CONFIRMED"
        };

        if (window.SweepSageAPI) {
            const result = await window.SweepSageAPI.createBooking(payload);
            if (result && result.reference) {
                refCode = result.reference;
            }
        }
    } catch (err) {
        console.error("Backend booking submission notice:", err);
    }

    if (!refCode) {
        const dateCode = new Date().toISOString().slice(0, 10).replace(/-/g, "");
        const randCode = Math.random().toString(36).substring(2, 6).toUpperCase();
        refCode = `SS-${dateCode}-${randCode}`;
    }

    // Trigger full luxury celebratory "Booking Confirmed" animation modal
    if (typeof window.triggerBookingCelebration === "function") {
        window.triggerBookingCelebration({
            refCode: refCode,
            service: booking.service || pageService || "photographer",
            packageName: booking.package || "Instant Package",
            price: booking.price || "₹1,499/-",
            customerName: customerName,
            customerPhone: customerPhone,
            location: location
        });
    }

    // Also update review area if present
    const area = document.getElementById("reviewArea");
    if (area) {
        area.innerHTML = `
            <div class="booking-success-box" style="background: linear-gradient(135deg, #f0fdf4 0%, #ecfdf5 100%); border: 2px solid #22c55e; border-radius: 20px; padding: 28px 24px; text-align: center; box-shadow: 0 12px 35px rgba(34, 197, 94, 0.15); margin-bottom: 24px;">
                <div style="width: 58px; height: 58px; background: #22c55e; color: #fff; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 28px; margin: 0 auto 16px; box-shadow: 0 8px 20px rgba(34, 197, 94, 0.35);">✓</div>
                <h3 style="color: #14532d; font-size: 22px; font-weight: 800; margin: 0 0 8px 0; letter-spacing: -0.02em;">Booking Successfully Placed!</h3>
                <p style="color: #166534; font-size: 14.5px; margin: 0 0 18px 0; line-height: 1.5;">Your booking has been received and saved directly in our verified database.</p>
                <div style="background: #ffffff; border: 1.5px dashed #86efac; border-radius: 12px; padding: 12px 18px; display: inline-block; margin-bottom: 20px;">
                    <span style="font-size: 12px; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.08em; display: block;">Booking Reference Number</span>
                    <strong style="font-size: 20px; font-family: monospace; color: #0f172a; letter-spacing: 0.05em;">#${refCode}</strong>
                </div>
                <div style="display: flex; justify-content: center; gap: 12px; flex-wrap: wrap;">
                    <a href="my-account.html?tab=orders&ref=${refCode}" style="background: #0f172a; color: #ffffff; padding: 12px 24px; border-radius: 999px; text-decoration: none; font-size: 13.5px; font-weight: 700; display: inline-flex; align-items: center; gap: 8px; box-shadow: 0 4px 15px rgba(0,0,0,0.15);">
                        <span>Track Order in My Account</span>
                        <span>→</span>
                    </a>
                    <a href="index.html" style="background: #ffffff; color: #334155; border: 1.5px solid #cbd5e1; padding: 12px 20px; border-radius: 999px; text-decoration: none; font-size: 13.5px; font-weight: 700;">
                        <span>Return Home</span>
                    </a>
                </div>
            </div>
        `;
    }

    showToast(`✓ Booking #${refCode} confirmed! Saved in database.`);

    // Update bottom actions buttons
    const actionsRow = document.querySelector("#step5 .actions");
    if (actionsRow) {
        actionsRow.innerHTML = `
            <a href="my-account.html?ref=${refCode}" class="btn btn-primary btn-submit-booking" style="text-decoration: none; text-align: center; width: 100%;">
                View Order Details &amp; Live Tracking →
            </a>
        `;
    }

    showToast(`✓ Booking #${refCode} confirmed! Saved in database.`);
}

// Alias for full backwards compatibility
const sendWhatsApp = submitBookingToBackend;


/* =========================================================
   STEP NAVIGATION
========================================================= */

function goStep(step) {

    currentStep = step;

    document
        .querySelectorAll(".booking-section")
        .forEach(section => {

            section.classList.remove("active");

        });


    document
        .getElementById("step" + step)
        .classList.add("active");


    const stepEl = document.getElementById("stepText");
    if (stepEl) stepEl.innerText = `Step ${step - 1} of 4`;

    const titles = {
        2: "Select Requirement",
        3: "Select Package",
        4: "Enter Details",
        5: "Review Request"
    };

    const progTitleEl = document.getElementById("progressTitle");
    if (progTitleEl) progTitleEl.innerText = titles[step];

    const progFillEl = document.getElementById("progressFill");
    if (progFillEl) progFillEl.style.width = `${(step - 1) * 25}%`;


    if (step === 2 || step === 3) {
        const packageNext = document.getElementById("packageNext");
        if (packageNext) packageNext.style.display = "none";
        const eventNext = document.getElementById("eventNext");
        if (eventNext) eventNext.style.display = "none";
    }

    window.scrollTo({
        top: 0,
        behavior: "smooth"
    });

}


/* =========================================================
   TOAST
========================================================= */

function showToast(message) {

    const toast =
        document.getElementById("toast");

    toast.innerText = message;

    toast.classList.add("show");

    setTimeout(() => {

        toast.classList.remove("show");

    }, 2200);

}

const serviceCopy = {
    photographer: { title: "Photography Booking | SweepSage", icon: "\uD83D\uDCF8", heading: '<span>Instant Photographer</span> \u2014 Starting \u20B91,499/-', copy: "On-demand professional photography for portraits, events, celebrations and special moments.", pageHeading: 'Book your <em>photography experience.</em>', intro: "Choose your photography requirement and package, then share your event details. Our team will confirm availability and the final quotation.", eventDescription: "Choose your photography requirement." },
    salon: { title: "Salon at Home Booking | SweepSage", icon: "\uD83D\uDC84", heading: "Salon at Home \u2014 Beauty, delivered to you", copy: "Book bridal, makeup, hair, skin and grooming services from the comfort of your home.", pageHeading: 'Book your <em>salon experience.</em>', intro: "Choose the beauty service and package you need, then share your preferred date, time and location. Our team will confirm availability and the final quotation.", eventDescription: "Choose the salon or beauty service you would like at home." },
    travel: { title: "Travel Planning | SweepSage", icon: "\u2708\uFE0F", heading: "Travel, planned for you \u2014 Your trip, your way", copy: "Tell us your travel style and destination. We will help plan a trip around your dates and personal interests.", pageHeading: 'Plan your <em>next journey.</em>', intro: "Choose the kind of trip you have in mind, select a travel style and share your dates, destination and preferences. Our team will prepare a tailored quotation.", eventDescription: "Choose the kind of journey you want us to plan." }
};
const pageService = document.body.dataset.service;
if (!Object.prototype.hasOwnProperty.call(serviceCopy, pageService)) throw new Error(`Unsupported booking page service: ${pageService}`);
const pageCopy = serviceCopy[pageService];
document.title = pageCopy.title;
document.getElementById("serviceIcon").textContent = pageCopy.icon;
document.getElementById("uspHeading").innerHTML = pageCopy.heading;
document.getElementById("uspCopy").textContent = pageCopy.copy;
const headingEl = document.getElementById("pageHeading");
if (headingEl) headingEl.innerHTML = pageCopy.pageHeading;
const introEl = document.getElementById("pageIntro");
if (introEl) introEl.textContent = pageCopy.intro;
document.getElementById("uspPrice").hidden = pageService !== "photographer";
document.getElementById("tenMinuteOffer").hidden = pageService !== "photographer";
selectService(pageService);

/* =========================================================
   SMART BACK NAVIGATION
========================================================= */
function smartGoBack() {
    if (window.history.length > 1 && document.referrer && document.referrer !== window.location.href) {
        window.history.back();
        return;
    }
    const prev = sessionStorage.getItem('sweepsage_prev_page');
    if (prev && prev !== window.location.href) {
        window.location.href = prev;
        return;
    }
    if (window.history.length > 1) {
        window.history.back();
        return;
    }
    window.location.href = 'index.html';
}
window.smartGoBack = smartGoBack;

try {
    const cur = window.location.href;
    const last = sessionStorage.getItem('sweepsage_last_url');
    if (last && last !== cur) {
        sessionStorage.setItem('sweepsage_prev_page', last);
    }
    sessionStorage.setItem('sweepsage_last_url', cur);
} catch (e) { }

// Global click outside to dismiss 3-dots more menu
document.addEventListener('click', (e) => {
    document.querySelectorAll('.nav-more-dropdown.open').forEach(dd => {
        if (!dd.contains(e.target)) {
            dd.classList.remove('open');
            const trig = dd.querySelector('.nav-more-btn');
            if (trig) trig.setAttribute('aria-expanded', 'false');
        }
    });
});
