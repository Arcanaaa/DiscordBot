"""
🎫 Premium Templates Store Bot — Enhanced Edition
===================================================
Requirements:
    pip install discord.py

Commands:
    /store          - Display the store embed (anyone)
    /addproduct     - Add a new product [Admin]
    /removeproduct  - Remove a product [Admin]
    /editproduct    - Edit price, emoji, name, slots, or status [Admin]
    /listproducts   - Show all products with config [Admin]
    /setthumbnail   - Upload thumbnail image for a product [Admin]
    /deliver        - Mark as purchased & send file to buyer [Admin]
    /closeticket    - Close an order ticket channel [Admin]
"""

import discord
from discord import app_commands
from discord.ext import commands
import datetime

# ─── CONFIG ──────────────────────────────────────────────────────────────────
BOT_TOKEN        = "MTQ3NDY1MDk5MTU5MTk0ODMyMQ.GacVTp.YxWX4qEgTmZQaOM4CAmMSGD5Bypd_PIM6yJEUQ"
ADMIN_ROLE_NAME  = "File Holder"
STORE_COLOR      = 0xFFD700
PAYMENT_METHODS  = "USD, Robux, USDT ERC-20"
FOOTER_TEXT      = "⚡ Mocdl Files • Premium Game Templates"

# Category name where ticket channels will be created
# Create a category in your server named exactly this, or change it below

# ─── IN-MEMORY STORE DATA ─────────────────────────────────────────────────────
products: list[dict] = [
    {
        "name": "Jump to Steal Lucky Block",
        "emoji": "🍀",
        "price": 38.00,
        "slots": 4,
        "sold_out": False,
        "thumbnail": None,
    },
    {
        "name": "Break a Lucky Block",
        "emoji": "💥",
        "price": 40.00,
        "slots": 2,
        "sold_out": False,
        "thumbnail": None,
    },
]

# ─── BOT SETUP ───────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree


# ─── HELPERS ─────────────────────────────────────────────────────────────────
def is_admin(interaction: discord.Interaction) -> bool:
    if interaction.user.guild_permissions.administrator:
        return True
    return any(r.name == ADMIN_ROLE_NAME for r in interaction.user.roles)


def get_product(name: str) -> dict | None:
    return next((p for p in products if p["name"].lower() == name.lower()), None)


async def get_or_create_orders_channel(guild: discord.Guild) -> discord.TextChannel | None:
    """Get the #orders channel. Returns None if not found."""
    return discord.utils.get(guild.text_channels, name="orders")


def build_store_embed() -> discord.Embed:
    available   = [p for p in products if not p["sold_out"]]
    sold_out    = [p for p in products if p["sold_out"]]
    avail_count = len(available)
    total       = len(products)

    embed = discord.Embed(
        title="╔══ 🏪 PREMIUM TEMPLATES STORE ══╗",
        description=(
            "```\n"
            "  ✦  Welcome to the Official Template Shop  ✦\n"
            "  High-quality Roblox game templates\n"
            "  for creators who demand the best.\n"
            "```\n"
            f"> 📦 **{avail_count}** available out of **{total}** total products\n"
            f"> 💳 Payment: **{PAYMENT_METHODS}**"
        ),
        color=STORE_COLOR,
        timestamp=datetime.datetime.now(datetime.timezone.utc),
    )

    if available:
        lines = []
        for p in available:
            slot_badge = f"`{p['slots']} slots`" if p["slots"] is not None else "`∞ unlimited`"
            lines.append(
                f"╠ {p['emoji']}  **{p['name']}**\n"
                f"┗ 💵 `${p['price']:.2f}`  •  🎟️ {slot_badge}  •  ✅ **IN STOCK**"
            )
        embed.add_field(
            name="━━━━━━━━ 🟢  AVAILABLE NOW  🟢 ━━━━━━━━",
            value="\n\n".join(lines),
            inline=False,
        )
    else:
        embed.add_field(
            name="━━━━━━━━ 🟢  AVAILABLE NOW  🟢 ━━━━━━━━",
            value="```diff\n- No products available at the moment.\n  Check back soon!\n```",
            inline=False,
        )

    if sold_out:
        lines = [
            f"🔴 {p['emoji']}  ~~**{p['name']}**~~  —  `${p['price']:.2f}`"
            for p in sold_out
        ]
        embed.add_field(
            name="━━━━━━━━ 🔴  SOLD OUT  🔴 ━━━━━━━━",
            value="\n".join(lines),
            inline=False,
        )

    embed.add_field(
        name="━━━━━━━━ 🛒  HOW TO PURCHASE  🛒 ━━━━━━━━",
        value=(
            "```\n"
            "  1.  Click the 🛒 Buy Now button below\n"
            "  2.  Select your desired template\n"
            "  3.  A private ticket channel opens!\n"
            "  4.  Pay & receive all your files!\n"
            "```"
        ),
        inline=False,
    )

    embed.add_field(
        name="🛡️  Guarantee",
        value=(
            "> ✔️ Full source files\n"
            "> ✔️ Documentation included\n"
            "> ✔️ After-purchase support"
        ),
        inline=True,
    )
    embed.add_field(
        name="⚡  Response Time",
        value=(
            "> 🕐 Within 24 hours\n"
            "> 📩 DM or ticket\n"
            "> 🌍 Worldwide available"
        ),
        inline=True,
    )

    embed.set_footer(text=FOOTER_TEXT + "  •  All prices in USD")
    return embed


def build_store_view() -> discord.ui.View:
    view = discord.ui.View(timeout=None)
    view.add_item(BuyButton())
    view.add_item(SupportButton())
    return view


# ─── BUY BUTTON ──────────────────────────────────────────────────────────────
class BuyButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            label="Buy Now",
            style=discord.ButtonStyle.success,
            emoji="🛒",
            custom_id="store:buy",
            row=0,
        )

    async def callback(self, interaction: discord.Interaction):
        available = [p for p in products if not p["sold_out"]]
        if not available:
            embed = discord.Embed(
                title="❌ Out of Stock",
                description="No products are available right now.\nCheck back soon!",
                color=0xFF4444,
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return

        embed = discord.Embed(
            title="🛒  Select Your Template",
            description=(
                "Choose a product from the dropdown below.\n"
                "A **private ticket channel** will be created for your order!\n\n"
                f"💳 **Payment Methods:** {PAYMENT_METHODS}"
            ),
            color=STORE_COLOR,
        )
        embed.set_footer(text="This selection expires in 60 seconds.")
        await interaction.response.send_message(embed=embed, view=ProductSelectView(), ephemeral=True)


# ─── SUPPORT BUTTON ──────────────────────────────────────────────────────────
class SupportButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            label="Support",
            style=discord.ButtonStyle.secondary,
            emoji="💬",
            custom_id="store:support",
            row=0,
        )

    async def callback(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="💬  Need Help?",
            description=(
                "Our support team is ready to assist!\n\n"
                "**📩 DM an Admin** — quick questions\n"
                "**🎫 Open a Ticket** — purchase support\n\n"
                "We typically respond within **24 hours**."
            ),
            color=0x5865F2,
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)


# ─── CLOSE TICKET BUTTON ─────────────────────────────────────────────────────
class CloseTicketButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            label="Close Ticket",
            style=discord.ButtonStyle.danger,
            emoji="🔒",
            custom_id="ticket:close",
            row=0,
        )

    async def callback(self, interaction: discord.Interaction):
        if not is_admin(interaction):
            await interaction.response.send_message("❌ Only admins can close tickets.", ephemeral=True)
            return
        await interaction.response.send_message("🔒 Closing ticket in 3 seconds...")
        await discord.utils.sleep_until(
            datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=3)
        )
        await interaction.channel.delete(reason=f"Ticket closed by {interaction.user}")


# ─── PRODUCT SELECT ───────────────────────────────────────────────────────────
class ProductSelect(discord.ui.Select):
    def __init__(self):
        available = [p for p in products if not p["sold_out"]]
        options = [
            discord.SelectOption(
                label=p["name"],
                value=p["name"],
                emoji=p["emoji"],
                description=(
                    f"${p['price']:.2f}  •  "
                    f"{str(p['slots']) + ' slots left' if p['slots'] is not None else 'Unlimited slots'}"
                ),
            )
            for p in available
        ]
        super().__init__(
            placeholder="✦  Choose your template...",
            options=options,
            custom_id="store:select",
        )

    async def callback(self, interaction: discord.Interaction):
        product = get_product(self.values[0])
        if not product:
            await interaction.response.send_message("❌ Product not found.", ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True)

        guild      = interaction.guild
        buyer      = interaction.user
        admin_role = discord.utils.get(guild.roles, name=ADMIN_ROLE_NAME)

        # ── Get or auto-create #orders channel ──────────────────
        orders_channel = await get_or_create_orders_channel(guild)
        if not orders_channel:
            await interaction.followup.send(
                "❌ Could not find the **#orders** channel! Please create a channel named exactly `orders` in your server.",
                ephemeral=True,
            )
            return

        # ── Build order notification embed ──────────────────────
        slot_text = f"{product['slots']} slots remaining" if product["slots"] is not None else "Unlimited"
        thumbnail = product.get("thumbnail")

        order_embed = discord.Embed(
            title=f"🛒  New Order! — {product['emoji']} {product['name']}",
            description=(
                f"**Buyer:** {buyer.mention} ({buyer.name})\n"
                f"**Product:** {product['emoji']} {product['name']}\n"
                f"**Price:** `${product['price']:.2f}`\n"
                f"**Availability:** {slot_text}\n"
                f"**Payment Methods:** {PAYMENT_METHODS}\n\n"
                "```\n"
                "  Please contact the buyer above to\n"
                "  confirm payment and send their files!\n"
                "```"
            ),
            color=STORE_COLOR,
            timestamp=datetime.datetime.now(datetime.timezone.utc),
        )
        if thumbnail:
            order_embed.set_thumbnail(url=thumbnail)
        order_embed.set_footer(text=FOOTER_TEXT)

        # Ping admin in #orders channel
        ping = f"{admin_role.mention if admin_role else '@File Holder'}"
        await orders_channel.send(content=ping, embed=order_embed)

        # ── Confirm to buyer (ephemeral) ─────────────────────────
        confirm_embed = discord.Embed(
            title="✅  Order Submitted!",
            description=(
                f"Your order for **{product['emoji']} {product['name']}** has been received!\n\n"
                "An admin will **DM you shortly** to complete the payment and send your files.\n\n"
                f"💳 **Payment Methods:** {PAYMENT_METHODS}"
            ),
            color=0x00CC66,
        )
        confirm_embed.set_footer(text=FOOTER_TEXT)
        await interaction.followup.send(embed=confirm_embed, ephemeral=True)


class ProductSelectView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)
        self.add_item(ProductSelect())


# ─── SLASH COMMANDS ───────────────────────────────────────────────────────────
@tree.command(name="store", description="Display the Premium Templates Store")
@app_commands.describe(mention="Who to notify when posting the store (optional)")
@app_commands.choices(mention=[
    app_commands.Choice(name="@everyone",      value="everyone"),
    app_commands.Choice(name="@here",          value="here"),
    app_commands.Choice(name="@Member (role)", value="member"),
    app_commands.Choice(name="No mention",     value="none"),
])
async def store_command(
    interaction: discord.Interaction,
    mention: app_commands.Choice[str] = None,
):
    mention_text = ""
    if mention:
        if mention.value == "everyone":
            mention_text = "@everyone"
        elif mention.value == "here":
            mention_text = "@here"
        elif mention.value == "member":
            member_role = discord.utils.get(interaction.guild.roles, name="Member")
            if member_role:
                mention_text = member_role.mention
            else:
                await interaction.response.send_message(
                    "⚠️ No role named **Member** found in this server.",
                    ephemeral=True,
                )
                return

    await interaction.response.send_message(
        content=mention_text if mention_text else None,
        embed=build_store_embed(),
        view=build_store_view(),
    )


@tree.command(name="deliver", description="[Admin] Mark order as paid & deliver the file to buyer")
@app_commands.describe(
    member="The buyer to deliver the file to",
    product_name="Name of the purchased product",
    file="The file to deliver to the buyer",
    note="Optional note to include with the delivery",
)
async def deliver(
    interaction: discord.Interaction,
    member: discord.Member,
    product_name: str,
    file: discord.Attachment,
    note: str = None,
):
    if not is_admin(interaction):
        await interaction.response.send_message("❌ You don't have permission.", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)

    product = get_product(product_name)
    price_text = f"${product['price']:.2f}" if product else "N/A"

    # ── DM the buyer with the file ──────────────────────────────
    try:
        dm_embed = discord.Embed(
            title="🎉  Your Order Has Been Delivered!",
            description=(
                f"Hey {member.mention}! Your purchase is complete! 🎊\n\n"
                f"**Product:** {product['emoji'] + '  ' if product else ''}{product_name}\n"
                f"**Price Paid:** `{price_text}`\n\n"
                + (f"**Note from seller:** {note}\n\n" if note else "")
                + "Your file is attached below. Thank you for your purchase!\n"
                "Feel free to reach out if you need any help. 😊"
            ),
            color=0x00CC66,
            timestamp=datetime.datetime.now(datetime.timezone.utc),
        )
        dm_embed.set_footer(text=FOOTER_TEXT)

        # Download attachment and re-send as file
        import io
        file_bytes = await file.read()

        # Discord free server limit is 8MB
        if len(file_bytes) > 8 * 1024 * 1024:
            await interaction.followup.send(
                f"❌ File is too large ({len(file_bytes) // (1024*1024)}MB). Discord free servers allow max **8MB**. "
                f"Try compressing the file or use a file sharing link (Google Drive, Mediafire, etc.) instead.",
                ephemeral=True,
            )
            return

        discord_file = discord.File(
            fp=io.BytesIO(file_bytes),
            filename=file.filename,
        )
        await member.send(embed=dm_embed, file=discord_file)
        dm_sent = True
    except discord.Forbidden:
        dm_sent = False

    # ── Post delivery confirmation in current channel ───────────
    confirm_embed = discord.Embed(
        title="📦  Order Delivered!",
        description=(
            f"✅ **{member.mention}** has received their order!\n\n"
            f"**Product:** {product_name}\n"
            f"**File:** `{file.filename}`\n"
            + (f"**Note:** {note}\n" if note else "")
            + ("\n📩 File sent via DM!" if dm_sent else "\n⚠️ Could not DM user — their DMs may be closed. Send the file here manually.")
        ),
        color=0x00CC66 if dm_sent else 0xFFAA00,
        timestamp=datetime.datetime.now(datetime.timezone.utc),
    )
    confirm_embed.set_footer(text=f"Delivered by {interaction.user} • {FOOTER_TEXT}")
    await interaction.channel.send(embed=confirm_embed)
    await interaction.followup.send("✅ Delivery complete!", ephemeral=True)


@tree.command(name="closeticket", description="[Admin] Close and delete this ticket channel")
async def close_ticket(interaction: discord.Interaction):
    if not is_admin(interaction):
        await interaction.response.send_message("❌ Only admins can close tickets.", ephemeral=True)
        return
    if not interaction.channel.name.startswith("order-"):
        await interaction.response.send_message("❌ This command can only be used in a ticket channel.", ephemeral=True)
        return

    await interaction.response.send_message("🔒 Closing ticket in 3 seconds...")
    await discord.utils.sleep_until(
        datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=3)
    )
    await interaction.channel.delete(reason=f"Ticket closed by {interaction.user}")


@tree.command(name="addproduct", description="[Admin] Add a new product to the store")
@app_commands.describe(
    name="Product name", emoji="Emoji", price="Price in USD",
    slots="Slots available (empty = unlimited)", sold_out="Mark as sold out?",
    thumbnail="Direct image URL (optional)",
)
async def add_product(
    interaction: discord.Interaction,
    name: str, emoji: str, price: float,
    slots: int = None, sold_out: bool = False, thumbnail: str = None,
):
    if not is_admin(interaction):
        await interaction.response.send_message("❌ You don't have permission.", ephemeral=True)
        return
    if get_product(name):
        await interaction.response.send_message(f"❌ **{name}** already exists.", ephemeral=True)
        return

    products.append({"name": name, "emoji": emoji, "price": price, "slots": slots, "sold_out": sold_out, "thumbnail": thumbnail})
    slot_text = f"{slots} slots" if slots is not None else "Unlimited"
    embed = discord.Embed(
        title="✅  Product Added",
        description=f"{emoji} **{name}**\n💵 `${price:.2f}` • 🎟️ {slot_text} • {'🔴 Sold Out' if sold_out else '🟢 Available'}",
        color=0x00CC66,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@tree.command(name="removeproduct", description="[Admin] Remove a product from the store")
@app_commands.describe(name="Exact product name to remove")
async def remove_product(interaction: discord.Interaction, name: str):
    if not is_admin(interaction):
        await interaction.response.send_message("❌ You don't have permission.", ephemeral=True)
        return
    product = get_product(name)
    if not product:
        await interaction.response.send_message(f"❌ No product named **{name}** found.", ephemeral=True)
        return
    products.remove(product)
    embed = discord.Embed(
        title="🗑️  Product Removed",
        description=f"{product['emoji']} **{product['name']}** removed from the store.",
        color=0xFF4444,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@tree.command(name="editproduct", description="[Admin] Edit a product's details")
@app_commands.describe(
    name="Exact current product name", new_name="New name (optional)",
    new_emoji="New emoji (optional)", new_price="New price (optional)",
    new_slots="New slots, -1 = unlimited (optional)", sold_out="Change status (optional)",
)
async def edit_product(
    interaction: discord.Interaction, name: str,
    new_name: str = None, new_emoji: str = None,
    new_price: float = None, new_slots: int = None, sold_out: bool = None,
):
    if not is_admin(interaction):
        await interaction.response.send_message("❌ You don't have permission.", ephemeral=True)
        return
    product = get_product(name)
    if not product:
        await interaction.response.send_message(f"❌ No product named **{name}** found.", ephemeral=True)
        return

    changes = []
    if new_name:   product["name"] = new_name;   changes.append(f"Name → **{new_name}**")
    if new_emoji:  product["emoji"] = new_emoji;  changes.append(f"Emoji → {new_emoji}")
    if new_price is not None: product["price"] = new_price; changes.append(f"Price → **${new_price:.2f}**")
    if new_slots == -1:       product["slots"] = None;       changes.append("Slots → **Unlimited**")
    elif new_slots is not None and new_slots > 0:
        product["slots"] = new_slots; changes.append(f"Slots → **{new_slots}**")
    if sold_out is not None:
        product["sold_out"] = sold_out
        changes.append(f"Status → **{'🔴 Sold Out' if sold_out else '🟢 Available'}**")

    if not changes:
        await interaction.response.send_message("⚠️ No changes provided.", ephemeral=True)
        return

    embed = discord.Embed(
        title=f"✏️  Updated: {product['emoji']} {product['name']}",
        description="\n".join(f"• {c}" for c in changes),
        color=0xFFD700,
    )
    await interaction.response.send_message(embed=embed, ephemeral=True)


@tree.command(name="setthumbnail", description="[Admin] Upload a thumbnail image for a product")
@app_commands.describe(name="Exact product name", image="Upload thumbnail image")
async def set_thumbnail(interaction: discord.Interaction, name: str, image: discord.Attachment):
    if not is_admin(interaction):
        await interaction.response.send_message("❌ You don't have permission.", ephemeral=True)
        return
    product = get_product(name)
    if not product:
        await interaction.response.send_message(f"❌ No product named **{name}** found.", ephemeral=True)
        return
    if not image.content_type or not image.content_type.startswith("image/"):
        await interaction.response.send_message("❌ Please upload a valid image.", ephemeral=True)
        return

    product["thumbnail"] = image.url
    embed = discord.Embed(
        title="🖼️  Thumbnail Updated",
        description=f"{product['emoji']} **{product['name']}** now has a thumbnail!",
        color=0x00CC66,
    )
    embed.set_thumbnail(url=image.url)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@tree.command(name="listproducts", description="[Admin] View all products and their config")
async def list_products(interaction: discord.Interaction):
    if not is_admin(interaction):
        await interaction.response.send_message("❌ You don't have permission.", ephemeral=True)
        return
    if not products:
        await interaction.response.send_message("No products found.", ephemeral=True)
        return

    lines = []
    for i, p in enumerate(products, 1):
        slot_text = f"{p['slots']} slots" if p["slots"] is not None else "Unlimited"
        status = "🔴 Sold Out" if p["sold_out"] else "🟢 Available"
        lines.append(f"`{i:02}.` {p['emoji']} **{p['name']}** — `${p['price']:.2f}` | {slot_text} | {status}")

    embed = discord.Embed(
        title="📋  All Products",
        description="\n".join(lines),
        color=STORE_COLOR,
        timestamp=datetime.datetime.now(datetime.timezone.utc),
    )
    embed.set_footer(text=f"{len(products)} total products")
    await interaction.response.send_message(embed=embed, ephemeral=True)


# ─── EVENTS ───────────────────────────────────────────────────────────────────
@bot.event
async def on_ready():
    bot.add_view(build_store_view())
    # Re-register close ticket button for persistence
    view = discord.ui.View(timeout=None)
    view.add_item(CloseTicketButton())
    bot.add_view(view)

    await tree.sync()
    print(f"✅ Logged in as {bot.user} (ID: {bot.user.id})")
    print("📋 Commands: /store /addproduct /removeproduct /editproduct /listproducts /setthumbnail /deliver /closeticket")


# ─── RUN ─────────────────────────────────────────────────────────────────────
bot.run(BOT_TOKEN)