/**
 * SWEEPSAGE CLIENT API ENGINE (api.js)
 * Production-ready REST API Client connecting Frontend with FastAPI & SQLite.
 * Provides resilient operations with seamless online-first execution and
 * graceful offline caching fallback.
 */

(function () {
  const STORAGE_KEYS = {
    offlineBookings: "sweepsageOfflineBookings",
    adminNotes: "sweepsage_admin_notes",
    adminAuthToken: "sweepsage_admin_token"
  };

  const DEFAULT_INITIAL_BOOKINGS = [];

  function getStoredBookings() {
    try {
      const stored = localStorage.getItem(STORAGE_KEYS.offlineBookings);
      if (stored !== null) {
        const list = JSON.parse(stored);
        if (Array.isArray(list)) {
          return list;
        }
      }
    } catch (_) {}
    return [];
  }

  function saveStoredBookings(bookings) {
    try {
      localStorage.setItem(STORAGE_KEYS.offlineBookings, JSON.stringify(bookings));
    } catch (e) {
      console.warn("[SweepSage API] Could not persist to localStorage:", e);
    }
  }

  const LOCAL_FALLBACK_KEYS = {
    admins: "sweepsage_local_admins_v3",
    session: "sweepsage_local_session",
    creators: "sweepsage_local_creators",
    vip: "sweepsage_local_vip",
    payouts: "sweepsage_local_payouts"
  };

  function getLocalList(key, defaultVal = []) {
    try {
      const raw = localStorage.getItem(key);
      if (raw !== null) {
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) return parsed;
      }
    } catch (_) {}
    return defaultVal;
  }

  function saveLocalList(key, list) {
    try {
      localStorage.setItem(key, JSON.stringify(list));
    } catch (_) {}
  }

  async function hashLocalPassword(password, salt) {
    const data = new TextEncoder().encode(`${salt}:${password}`);
    if (window.crypto && window.crypto.subtle) {
      const digest = await window.crypto.subtle.digest("SHA-256", data);
      return Array.from(new Uint8Array(digest)).map(b => b.toString(16).padStart(2, "0")).join("");
    }
    throw new Error("Secure WebCrypto context required");
  }

  function constantTimeEqual(a, b) {
    if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
    let diff = 0;
    for (let i = 0; i < a.length; i++) {
      diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
    }
    return diff === 0;
  }

  function getLocalAdmins() {
    const defaults = [
      {
        id: 1,
        email: "dubeyutkarsh461@gmail.com",
        name: "Utkarsh Dubey",
        role: "Founder",
        phone: "+91 9555826615",
        salt: "ss_adm_2026",
        password_hash: "a00712a9817fbaf99257fa47b171748cbab26b79f667a72514579652c53dcdce",
        active: 1
      }
    ];
    const stored = getLocalList(LOCAL_FALLBACK_KEYS.admins, null);
    if (!stored || !stored.length) {
      saveLocalList(LOCAL_FALLBACK_KEYS.admins, defaults);
      return defaults;
    }
    return stored;
  }

  function getAuthHeaders(extra = {}) {
    const headers = { ...extra };
    try {
      const token = localStorage.getItem(STORAGE_KEYS.adminAuthToken);
      if (token) {
        headers["Authorization"] = `Bearer ${token}`;
      }
    } catch (_) {}
    return headers;
  }

  const SweepSageAPI = {
    /**
     * Determine API base URL dynamically based on execution context.
     * Supports local dev server (port 8000), file:// preview, and production domains.
     */
    getBaseUrl: () => {
      if (typeof window !== "undefined" && window.SWEEPSAGE_API_URL) {
        return window.SWEEPSAGE_API_URL.replace(/\/+$/, "");
      }
      if (typeof window !== "undefined" && window.location) {
        // If file:// protocol or frontend dev server port (e.g. 5500, 3000, 8080)
        if (window.location.protocol === "file:") {
          return "http://127.0.0.1:8000";
        }
        if (window.location.port === "8000") {
          return "";
        }
        if (window.location.hostname === "localhost" || window.location.hostname === "127.0.0.1") {
          return "http://127.0.0.1:8000";
        }
      }
      // Production domain / Vercel deployment
      return "";
    },

    // ---------------------------------------------
    // HEALTH CHECK
    // ---------------------------------------------
    async checkHealth() {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/health`, { method: "GET" });
        if (res.ok) {
          const data = await res.json();
          return {
            status: "online",
            server_healthy: true,
            database: data.database || "SQLite",
            version: data.version || "3.0.0",
            counts: data.counts || {},
            time: data.time || new Date().toISOString()
          };
        }
      } catch (err) {
        console.warn("[SweepSage API] Health check failed, falling back to local storage:", err);
      }
      return {
        status: "offline",
        server_healthy: false,
        mode: "offline-fallback",
        database: "Local Cache (Offline)",
        time: new Date().toISOString()
      };
    },

    // ---------------------------------------------
    // CUSTOMER BOOKINGS API
    // ---------------------------------------------

    /**
     * Submit a customer booking to the FastAPI backend and persist in SQLite.
     * Falls back to offline queue if server is unreachable.
     */
    async createBooking(bookingData) {
      const base = this.getBaseUrl();

      // Normalize payload structure
      const payload = {
        service: bookingData.service || "general",
        event_id: bookingData.event_id || "",
        event_name: bookingData.event_name || "",
        package_name: bookingData.package_name || bookingData.package || "",
        price: bookingData.price || "",
        customer_name: bookingData.customer_name || bookingData.name || "Customer",
        customer_phone: bookingData.customer_phone || bookingData.phone || "",
        customer_email: bookingData.customer_email || bookingData.email || "",
        location: bookingData.location || bookingData.address || "",
        booking_date: bookingData.booking_date || bookingData.date || new Date().toISOString().slice(0, 10),
        booking_time: bookingData.booking_time || bookingData.time || "",
        details: bookingData.details || {},
        notes: bookingData.notes || bookingData.message || "",
        status: bookingData.status || "CONFIRMED"
      };

      try {
        const res = await fetch(`${base}/api/bookings`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload)
        });

        if (res.ok) {
          const result = await res.json();
          const serverBooking = result.booking || {
            ...payload,
            reference: result.reference,
            id: result.id,
            server_synced: true,
            created_at: new Date().toISOString()
          };

          // Cache in local storage for instant multi-page responsiveness
          const all = getStoredBookings();
          const filtered = all.filter(b => b.reference !== serverBooking.reference);
          filtered.unshift({ ...serverBooking, server_synced: true });
          saveStoredBookings(filtered);

          return {
            success: true,
            reference: result.reference || serverBooking.reference,
            id: result.id || serverBooking.id,
            booking: serverBooking,
            server_synced: true,
            database: "SQLite (Live)"
          };
        } else {
          const errData = await res.json().catch(() => ({}));
          console.warn("[SweepSage API] Backend returned error status:", res.status, errData);
          throw new Error(errData.detail || "Server rejected booking");
        }
      } catch (err) {
        console.warn("[SweepSage API] Server unreachable, recording offline booking:", err.message);

        // Explicit offline fallback: generate reference and mark NOT synced
        const dateCode = new Date().toISOString().slice(0, 10).replace(/-/g, "");
        const randCode = Math.random().toString(36).substring(2, 6).toUpperCase();
        const ref = `SS-${dateCode}-${randCode}`;

        const offlineBooking = {
          ...payload,
          id: Date.now(),
          reference: ref,
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
          server_synced: false,
          is_offline_pending_sync: true
        };

        const all = getStoredBookings();
        all.unshift(offlineBooking);
        saveStoredBookings(all);

        return {
          success: true,
          reference: ref,
          id: offlineBooking.id,
          booking: offlineBooking,
          server_synced: false,
          is_offline: true,
          message: "Booking saved in offline queue. Will sync to server when connection is restored."
        };
      }
    },

    /**
     * Fetch list of bookings from database with optional filters.
     */
    async getBookings(params = {}) {
      const base = this.getBaseUrl();
      const queryParts = [];

      if (params.service && params.service !== "all") queryParts.push(`service=${encodeURIComponent(params.service)}`);
      if (params.status && params.status !== "all") queryParts.push(`status=${encodeURIComponent(params.status)}`);
      if (params.search) queryParts.push(`search=${encodeURIComponent(params.search)}`);
      if (params.limit) queryParts.push(`limit=${encodeURIComponent(params.limit)}`);
      if (params.offset) queryParts.push(`offset=${encodeURIComponent(params.offset)}`);

      const qs = queryParts.length > 0 ? `?${queryParts.join("&")}` : "";

      try {
        const res = await fetch(`${base}/api/bookings${qs}`, { method: "GET" });
        if (res.ok) {
          const data = await res.json();
          if (data && Array.isArray(data.bookings)) {
            // Merge with local offline cache
            saveStoredBookings(data.bookings);
            return {
              success: true,
              bookings: data.bookings,
              total: data.total !== undefined ? data.total : data.bookings.length,
              source: "database"
            };
          }
        }
      } catch (err) {
        console.warn("[SweepSage API] Could not fetch bookings from server, using local storage cache:", err);
      }

      // Offline fallback: filter stored list locally
      let list = [...getStoredBookings()];
      if (params.service && params.service !== "all") {
        const s = params.service.toLowerCase();
        list = list.filter(b => (b.service || "").toLowerCase() === s);
      }
      if (params.status && params.status !== "all") {
        const st = params.status.toUpperCase();
        list = list.filter(b => (b.status || "").toUpperCase() === st);
      }
      if (params.search) {
        const q = params.search.toLowerCase();
        list = list.filter(b =>
          (b.customer_name || "").toLowerCase().includes(q) ||
          (b.customer_phone || "").toLowerCase().includes(q) ||
          (b.reference || "").toLowerCase().includes(q) ||
          (b.package_name || "").toLowerCase().includes(q) ||
          (b.location || "").toLowerCase().includes(q)
        );
      }

      return {
        success: true,
        bookings: list,
        total: list.length,
        source: "offline-cache"
      };
    },

    /**
     * Fetch a single booking by reference code.
     */
    async getBookingByReference(reference) {
      const cleanRef = String(reference).trim().replace("#", "");
      const base = this.getBaseUrl();

      try {
        const res = await fetch(`${base}/api/bookings/${encodeURIComponent(cleanRef)}`, { method: "GET" });
        if (res.ok) {
          const data = await res.json();
          if (data && data.booking) {
            return { success: true, booking: data.booking, source: "database" };
          }
        }
      } catch (err) {
        console.warn("[SweepSage API] getBookingByReference server fetch note:", err);
      }

      // Check local cache
      const stored = getStoredBookings();
      const match = stored.find(b => b.reference === cleanRef || b.reference === `#${cleanRef}` || String(b.id) === cleanRef);
      if (match) {
        return { success: true, booking: match, source: "offline-cache" };
      }

      return { success: false, message: `Booking ${reference} not found` };
    },

    /**
     * Update booking status (e.g. CONFIRMED, ON_WAY, COMPLETED, CANCELLED) and notes.
     */
    async updateBookingStatus(idOrRef, newStatus, notes, creator) {
      const cleanRef = String(idOrRef).trim().replace("#", "");
      const base = this.getBaseUrl();

      const patchBody = {};
      if (newStatus !== undefined) patchBody.status = newStatus;
      if (notes !== undefined) patchBody.notes = notes;
      if (creator !== undefined) patchBody.creator = creator;

      let serverUpdated = false;
      let updatedBooking = null;

      try {
        const res = await fetch(`${base}/api/bookings/${encodeURIComponent(cleanRef)}`, {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(patchBody)
        });

        if (res.ok) {
          const data = await res.json();
          updatedBooking = data.booking;
          serverUpdated = true;
        }
      } catch (err) {
        console.warn("[SweepSage API] updateBookingStatus server update failed:", err);
      }

      // Update local storage
      const all = getStoredBookings();
      const index = all.findIndex(b => b.reference === cleanRef || String(b.id) === cleanRef);

      if (index !== -1) {
        if (newStatus !== undefined) all[index].status = newStatus;
        if (notes !== undefined) all[index].notes = notes;
        if (creator !== undefined) all[index].creator = creator;
        all[index].updated_at = new Date().toISOString();
        all[index].server_synced = serverUpdated;
        saveStoredBookings(all);
        return { success: true, booking: updatedBooking || all[index], server_synced: serverUpdated };
      }

      if (updatedBooking) {
        all.unshift(updatedBooking);
        saveStoredBookings(all);
        return { success: true, booking: updatedBooking, server_synced: true };
      }

      return { success: false, message: "Booking not found" };
    },

    /**
     * Delete booking by ID or reference code.
     */
    async deleteBooking(idOrRef) {
      const cleanRef = String(idOrRef).trim().replace("#", "");
      const base = this.getBaseUrl();

      try {
        await fetch(`${base}/api/bookings/${encodeURIComponent(cleanRef)}`, {
          method: "DELETE",
          headers: getAuthHeaders(),
          credentials: "include"
        });
      } catch (err) {
        console.warn("[SweepSage API] deleteBooking server call notice:", err);
      }

      let all = getStoredBookings();
      all = all.filter(b => b.reference !== cleanRef && String(b.id) !== cleanRef);
      saveStoredBookings(all);
      return { success: true };
    },

    /**
     * Clear all bookings from server database and local cache.
     */
    async clearAllBookings() {
      const base = this.getBaseUrl();
      try {
        await fetch(`${base}/api/bookings/clear-all`, {
          method: "POST",
          headers: getAuthHeaders(),
          credentials: "include"
        });
      } catch (err) {
        console.warn("[SweepSage API] clearAllBookings server call notice:", err);
      }
      saveStoredBookings([]);
      try {
        localStorage.setItem(STORAGE_KEYS.offlineBookings, "[]");
      } catch (_) {}
      return { success: true };
    },

    // ---------------------------------------------
    // ADMIN DASHBOARD OVERVIEW METRICS
    // ---------------------------------------------
    async getAdminOverview() {
      const result = await this.getBookings({ limit: 500 });
      const all = result.bookings || [];

      const total = all.length;
      const pending = all.filter(b => (b.status || "").toUpperCase() === "PENDING").length;
      const confirmed = all.filter(b => (b.status || "").toUpperCase() === "CONFIRMED").length;
      const onWay = all.filter(b => (b.status || "").toUpperCase() === "ON_WAY").length;
      const completed = all.filter(b => (b.status || "").toUpperCase() === "COMPLETED").length;

      const revenue = all.reduce((sum, b) => {
        const num = parseInt(String(b.price || "0").replace(/[^0-9]/g, ""), 10);
        return sum + (isNaN(num) ? 0 : num);
      }, 0);

      return {
        bookings: {
          total,
          pending,
          confirmed,
          onWay,
          completed,
          revenue
        }
      };
    },

    // ---------------------------------------------
    // ADMIN AUTHENTICATION & SESSIONS
    // ---------------------------------------------
    async loginAdmin(email, password) {
      const base = this.getBaseUrl();
      const cleanEmail = (email || "").trim().toLowerCase();
      try {
        const res = await fetch(`${base}/api/admin/login`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          credentials: "include",
          body: JSON.stringify({ email: cleanEmail, password })
        });
        if (res.status !== 404 && res.status !== 405) {
          const data = await res.json().catch(() => ({}));
          if (res.ok && data && data.token) {
            localStorage.setItem(STORAGE_KEYS.adminAuthToken, data.token);
            return { success: true, token: data.token, email: data.email, name: data.name, role: data.role };
          }
          return { success: false, message: data.detail || "Invalid email or password" };
        }
      } catch (err) {
        console.warn("[SweepSage API] Python backend unreachable, using local auth fallback:", err);
      }

      // Static-host / offline fallback (when /api/admin/login is 404 on static hosting)
      const admins = getLocalAdmins();
      const user = admins.find(a => a.email.toLowerCase() === cleanEmail);
      let isValid = false;
      if (user && user.password_hash && user.salt) {
        try {
          const computed = await hashLocalPassword(password, user.salt);
          isValid = constantTimeEqual(computed, user.password_hash);
        } catch (_) {
          isValid = false;
        }
      }
      if (!user || !isValid) {
        return { success: false, message: "Invalid email or password" };
      }
      if (!user.active) {
        return { success: false, message: "Your account is pending approval. Please wait for an admin to accept your request." };
      }
      const token = "ss_local_" + Date.now();
      localStorage.setItem(STORAGE_KEYS.adminAuthToken, token);
      localStorage.setItem(LOCAL_FALLBACK_KEYS.session, JSON.stringify({ email: user.email, name: user.name, role: user.role, token }));
      return { success: true, token, email: user.email, name: user.name, role: user.role };
    },

    async registerAdmin(name, email, password, role = "Admin", phone = "") {
      const base = this.getBaseUrl();
      const cleanEmail = (email || "").trim().toLowerCase();
      try {
        const res = await fetch(`${base}/api/admin/register`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          credentials: "include",
          body: JSON.stringify({ name, email: cleanEmail, phone, password, role })
        });
        if (res.status !== 404 && res.status !== 405) {
          const data = await res.json().catch(() => ({}));
          if (res.ok && data && data.pending_approval) {
            return {
              success: true,
              pending_approval: true,
              email: data.email,
              message: data.message || "Approval request sent to sweepsage27@gmail.com."
            };
          }
          if (res.ok && data && data.token) {
            localStorage.setItem(STORAGE_KEYS.adminAuthToken, data.token);
            return { success: true, token: data.token, email: data.email, name: data.name, role: data.role };
          }
          return { success: false, message: data.detail || "Could not create admin ID" };
        }
      } catch (err) {
        console.warn("[SweepSage API] Admin register fallback:", err);
      }

      const admins = getLocalAdmins();
      if (admins.some(a => a.email.toLowerCase() === cleanEmail)) {
        return { success: false, message: "An admin request or account with this email already exists." };
      }
      const salt = "ss_reg_" + Date.now();
      let password_hash = "";
      try {
        password_hash = await hashLocalPassword(password, salt);
      } catch (_) {
        return { success: false, message: "Secure HTTPS context required to register." };
      }
      admins.unshift({ id: Date.now(), email: cleanEmail, name, phone, role, salt, password_hash, active: 0 });
      saveLocalList(LOCAL_FALLBACK_KEYS.admins, admins);
      return {
        success: true,
        pending_approval: true,
        email: cleanEmail,
        message: "Request submitted! An admin will review and approve your access in the Admin Panel."
      };
    },

    async getAdminUsers() {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/admin/users`, {
          method: "GET",
          headers: getAuthHeaders(),
          credentials: "include"
        });
        if (res.ok) return await res.json();
      } catch (_) {}
      return {
        success: true,
        users: getLocalAdmins().map(({ password_hash, salt, password, ...safeUser }) => safeUser)
      };
    },

    async resendAdminApproval(email) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/admin/resend-approval`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email })
        });
        if (res.status !== 404 && res.status !== 405) {
          const data = await res.json().catch(() => ({}));
          if (!res.ok) throw new Error(data.detail || "Could not resend approval request");
          return data;
        }
      } catch (err) {
        if (err.message && !err.message.includes("fetch")) throw err;
      }
      return { success: true, message: `Approval request noted for ${email}.` };
    },

    async forgotAdminPassword(email) {
      const base = this.getBaseUrl();
      const res = await fetch(`${base}/api/admin/forgot-password`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || "Python backend required for email OTP reset (run uvicorn main:app)");
      return data;
    },

    async resetAdminPassword(email, code, newPassword) {
      const base = this.getBaseUrl();
      const res = await fetch(`${base}/api/admin/reset-password`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, code, new_password: newPassword })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.detail || "Could not reset password");
      return data;
    },

    async approveAdminUser(id) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/admin/users/${encodeURIComponent(id)}/approve`, {
          method: "POST",
          headers: getAuthHeaders(),
          credentials: "include"
        });
        if (res.ok) return await res.json();
      } catch (_) {}
      const admins = getLocalAdmins().map(a => String(a.id) === String(id) ? { ...a, active: 1 } : a);
      saveLocalList(LOCAL_FALLBACK_KEYS.admins, admins);
      return { success: true, id };
    },

    async deleteAdminUser(id) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/admin/users/${encodeURIComponent(id)}`, {
          method: "DELETE",
          headers: getAuthHeaders(),
          credentials: "include"
        });
        if (res.status !== 404 && res.status !== 405) {
          const data = await res.json().catch(() => ({}));
          if (!res.ok) throw new Error(data.detail || "Failed to delete admin user");
          return data;
        }
      } catch (err) {
        if (err.message && !err.message.includes("fetch")) throw err;
      }
      const admins = getLocalAdmins().filter(a => String(a.id) !== String(id));
      saveLocalList(LOCAL_FALLBACK_KEYS.admins, admins);
      return { success: true, id };
    },

    async logoutAdmin() {
      const base = this.getBaseUrl();
      try {
        await fetch(`${base}/api/admin/logout`, {
          method: "POST",
          headers: getAuthHeaders(),
          credentials: "include"
        });
      } catch (_) {}
      localStorage.removeItem(STORAGE_KEYS.adminAuthToken);
      localStorage.removeItem(LOCAL_FALLBACK_KEYS.session);
      return { success: true };
    },

    async checkAdminSession() {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/admin/me`, {
          method: "GET",
          headers: getAuthHeaders(),
          credentials: "include"
        });
        if (res.ok) {
          return await res.json();
        }
        if (res.status === 401) {
          return { authenticated: false };
        }
      } catch (_) {}

      // Static-host fallback check
      try {
        const token = localStorage.getItem(STORAGE_KEYS.adminAuthToken) || "";
        const sess = JSON.parse(localStorage.getItem(LOCAL_FALLBACK_KEYS.session) || "null");
        if (token.startsWith("ss_local_") && sess && sess.email) {
          return { authenticated: true, email: sess.email, name: sess.name, role: sess.role };
        }
      } catch (_) {}
      return { authenticated: false };
    },

    async getAdminStats() {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/admin/stats`, {
          method: "GET",
          headers: getAuthHeaders(),
          credentials: "include"
        });
        if (res.ok) return await res.json();
      } catch (_) {}
      const bookings = getStoredBookings();
      const creators = getLocalList(LOCAL_FALLBACK_KEYS.creators);
      const vip = getLocalList(LOCAL_FALLBACK_KEYS.vip);
      const payouts = getLocalList(LOCAL_FALLBACK_KEYS.payouts);
      const rev = bookings.reduce((s, b) => s + (parseInt(String(b.price || "0").replace(/[^0-9]/g, ""), 10) || 0), 0);
      return {
        success: true,
        stats: {
          total_bookings: bookings.length,
          active_bookings: bookings.filter(b => ["CONFIRMED", "ON_WAY", "IN_PROGRESS", "PENDING"].includes((b.status || "").toUpperCase())).length,
          completed_bookings: bookings.filter(b => (b.status || "").toUpperCase() === "COMPLETED").length,
          total_revenue: rev,
          total_creators: creators.length,
          standby_creators: creators.filter(c => !(c.status || "").toLowerCase().includes("transit") && !(c.status || "").toLowerCase().includes("service")).length,
          busy_creators: creators.filter(c => (c.status || "").toLowerCase().includes("transit") || (c.status || "").toLowerCase().includes("service")).length,
          vip_count: vip.length,
          pending_payouts: payouts.filter(p => p.status !== "Settled & Paid").reduce((s, p) => s + Number(p.amount || 0), 0),
          disbursed_payouts: payouts.filter(p => p.status === "Settled & Paid").reduce((s, p) => s + Number(p.amount || 0), 0),
          crm_proposals: 0
        }
      };
    },

    // ---------------------------------------------
    // CREATORS ROSTER CRUD
    // ---------------------------------------------
    async getCreators() {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/creators`, { method: "GET", headers: getAuthHeaders(), credentials: "include" });
        if (res.ok) return await res.json();
      } catch (_) {}
      return { success: true, creators: getLocalList(LOCAL_FALLBACK_KEYS.creators) };
    },

    async createCreator(payload) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/creators`, {
          method: "POST",
          headers: getAuthHeaders({ "Content-Type": "application/json" }),
          credentials: "include",
          body: JSON.stringify(payload)
        });
        if (res.status !== 404 && res.status !== 405) {
          const data = await res.json().catch(() => ({}));
          if (!res.ok) throw new Error(data.detail || "Failed to onboard creator");
          return data;
        }
      } catch (err) {
        if (err.message && !err.message.includes("fetch")) throw err;
      }
      const list = getLocalList(LOCAL_FALLBACK_KEYS.creators);
      const item = { id: Date.now(), ...payload, rating: 5.0, shoots: 0, status: payload.status || "Standby • Ready", img: "image/founder.png" };
      list.unshift(item);
      saveLocalList(LOCAL_FALLBACK_KEYS.creators, list);
      return { success: true, creator: item };
    },

    async updateCreator(id, payload) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/creators/${encodeURIComponent(id)}`, {
          method: "PATCH",
          headers: getAuthHeaders({ "Content-Type": "application/json" }),
          credentials: "include",
          body: JSON.stringify(payload)
        });
        if (res.status !== 404 && res.status !== 405) {
          const data = await res.json().catch(() => ({}));
          if (!res.ok) throw new Error(data.detail || "Failed to update creator");
          return data;
        }
      } catch (err) {
        if (err.message && !err.message.includes("fetch")) throw err;
      }
      const list = getLocalList(LOCAL_FALLBACK_KEYS.creators).map(c => String(c.id) === String(id) ? { ...c, ...payload } : c);
      saveLocalList(LOCAL_FALLBACK_KEYS.creators, list);
      return { success: true };
    },

    async deleteCreator(id) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/creators/${encodeURIComponent(id)}`, {
          method: "DELETE",
          headers: getAuthHeaders(),
          credentials: "include"
        });
        if (res.ok) return await res.json();
      } catch (_) {}
      const list = getLocalList(LOCAL_FALLBACK_KEYS.creators).filter(c => String(c.id) !== String(id));
      saveLocalList(LOCAL_FALLBACK_KEYS.creators, list);
      return { success: true, id };
    },

    // ---------------------------------------------
    // VIP MEMBERS CRUD
    // ---------------------------------------------
    async getVipMembers(search = "") {
      const base = this.getBaseUrl();
      const qs = search ? `?search=${encodeURIComponent(search)}` : "";
      try {
        const res = await fetch(`${base}/api/vip${qs}`, { method: "GET", headers: getAuthHeaders(), credentials: "include" });
        if (res.ok) return await res.json();
      } catch (_) {}
      return { success: true, vip_members: getLocalList(LOCAL_FALLBACK_KEYS.vip) };
    },

    async createVipMember(payload) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/vip`, {
          method: "POST",
          headers: getAuthHeaders({ "Content-Type": "application/json" }),
          credentials: "include",
          body: JSON.stringify(payload)
        });
        if (res.status !== 404 && res.status !== 405) {
          const data = await res.json().catch(() => ({}));
          if (!res.ok) throw new Error(data.detail || "Failed to add VIP member");
          return data;
        }
      } catch (err) {
        if (err.message && !err.message.includes("fetch")) throw err;
      }
      const list = getLocalList(LOCAL_FALLBACK_KEYS.vip);
      const item = { id: Date.now(), ...payload, orders: 0, spend: 0 };
      list.unshift(item);
      saveLocalList(LOCAL_FALLBACK_KEYS.vip, list);
      return { success: true, member: item };
    },

    async deleteVipMember(id) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/vip/${encodeURIComponent(id)}`, {
          method: "DELETE",
          headers: getAuthHeaders(),
          credentials: "include"
        });
        if (res.ok) return await res.json();
      } catch (_) {}
      const list = getLocalList(LOCAL_FALLBACK_KEYS.vip).filter(v => String(v.id) !== String(id));
      saveLocalList(LOCAL_FALLBACK_KEYS.vip, list);
      return { success: true, id };
    },

    // ---------------------------------------------
    // PAYOUTS LEDGER CRUD
    // ---------------------------------------------
    async getPayouts() {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/payouts`, { method: "GET", headers: getAuthHeaders(), credentials: "include" });
        if (res.ok) return await res.json();
      } catch (_) {}
      return { success: true, payouts: getLocalList(LOCAL_FALLBACK_KEYS.payouts) };
    },

    async createPayout(payload) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/payouts`, {
          method: "POST",
          headers: getAuthHeaders({ "Content-Type": "application/json" }),
          credentials: "include",
          body: JSON.stringify(payload)
        });
        if (res.status !== 404 && res.status !== 405) {
          const data = await res.json().catch(() => ({}));
          if (!res.ok) throw new Error(data.detail || "Failed to create payout");
          return data;
        }
      } catch (err) {
        if (err.message && !err.message.includes("fetch")) throw err;
      }
      const list = getLocalList(LOCAL_FALLBACK_KEYS.payouts);
      const item = { id: Date.now(), ...payload, status: "Pending Release" };
      list.unshift(item);
      saveLocalList(LOCAL_FALLBACK_KEYS.payouts, list);
      return { success: true, payout: item };
    },

    async releasePayout(id) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/payouts/${encodeURIComponent(id)}/release`, {
          method: "POST",
          headers: getAuthHeaders(),
          credentials: "include"
        });
        if (res.ok) return await res.json();
      } catch (_) {}
      const list = getLocalList(LOCAL_FALLBACK_KEYS.payouts).map(p => String(p.id) === String(id) ? { ...p, status: "Settled & Paid" } : p);
      saveLocalList(LOCAL_FALLBACK_KEYS.payouts, list);
      return { success: true };
    },

    async releaseAllPayouts() {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/payouts/release-all`, {
          method: "POST",
          headers: getAuthHeaders(),
          credentials: "include"
        });
        if (res.ok) return await res.json();
      } catch (_) {}
      const list = getLocalList(LOCAL_FALLBACK_KEYS.payouts);
      let cnt = 0;
      const updated = list.map(p => {
        if (p.status !== "Settled & Paid") { cnt++; return { ...p, status: "Settled & Paid" }; }
        return p;
      });
      saveLocalList(LOCAL_FALLBACK_KEYS.payouts, updated);
      return { success: true, released_count: cnt };
    },

    async deletePayout(id) {
      const base = this.getBaseUrl();
      try {
        const res = await fetch(`${base}/api/payouts/${encodeURIComponent(id)}`, {
          method: "DELETE",
          headers: getAuthHeaders(),
          credentials: "include"
        });
        if (res.ok) return await res.json();
      } catch (_) {}
      const list = getLocalList(LOCAL_FALLBACK_KEYS.payouts).filter(p => String(p.id) !== String(id));
      saveLocalList(LOCAL_FALLBACK_KEYS.payouts, list);
      return { success: true, id };
    },

    // ---------------------------------------------
    // PARTNER STUBS
    // ---------------------------------------------
    async getPublicPartners() {
      return [];
    },
    async getPublicPartnerBySlug() {
      return null;
    },
    getStoredPartnerSession() {
      return null;
    },
    getStoredToken() {
      return localStorage.getItem(STORAGE_KEYS.adminAuthToken);
    },
    async logoutPartner() {
      localStorage.removeItem(STORAGE_KEYS.adminAuthToken);
    }
  };

  window.SweepSageAPI = SweepSageAPI;
})();
