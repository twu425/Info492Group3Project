Cool. Yeah, so I'm not sure, I guess I can use a little bit of information on the email,
but for our capstone and the whole kind of premises, you're supposed to find a product
within a certain theme or topic and explore that. And something we were curious about
was the bidding process for civil engineering processes, especially for targeting, initially
just Department of Transportation for California and Washington. But we're kind of starting
with California. And I think I was kind of curious about was like, I guess how the entire
bidding process itself worked. So when I was going to go in a round, I was kind of curious,
across from the bids for projects, often the difference between the first place and the
seventh place bid were often like very, very minuscule amounts for like million dollar
projects. So I'm just kind of curious, I don't know, I'm not sure if you have any insights
on my exact bidding process, but I can show a little bit of what we have and kind of repeat
or kind of your feedback in general. And I guess, I don't know, just jump.
Yeah. So just to give you a little background. So we did work with bidding data from three
perspectives. One was predicting prices. So you were trying, we did the studies that we
tried to look at historical data and then predict a good price, considering the new market
conditions and all of that. Another study that I did was about flagging, you know, these companies
when they compete in the same area, many times they know who competes with them on the projects.
So especially when they are projects in the local, so they know who competing with them.
And many times, even sometimes they talk to each other on the bids. Yeah. There were some cases
that companies make money out of the states, state sue them. And then they were inflating prices
because they work together and all of that. So we did a study about that also how we can use AI to
detect the patterns of unusual bids. So bids that then looks good. Yeah. So I know. So I saw your
email. I look at the stuff that you do. So do you want to show me some more and then I can provide
feedback from my perspective at least? Let me. Let me know if you can
see this. Oh, it's come back. Yeah. Give me one second. Yeah. Okay. Yeah. So.
Are you able to see this? Yes. Okay. Cool. So something I was working on before,
like so the demo that we sent to you was with like mock data and something we, I, or I, I
was working on this week was like trying to make the actual ingestion pipeline from like taking
what exists on the Caltransit website, parse the PDF and then store it, store in our database. And
then I guess like reformat it in a way that we can. So one comment that I have for you here is that
all of these DOTs, so they, they have a better way to get their data instead of using PDFs.
There are databases that data is stored in a CSV file. It was very good formatted. You might be
able to access those also. So if you Google, so that's bid X. So there's bid X. So it will come up.
So it's a comp is a large scale of data. So they collect all of the data through DOTs
and they put it in a, in a, in a format that you can download. So just, yeah, you are not limited
only to one area that you can find the PDFs everywhere in the country. All of those data
are retrievable in a good format somewhere you can find it. Yeah. Right. Yeah. So yeah, that makes
sense. I was looking at, I was looking at some websites below them were like login, you had to
like log in and stuff. So did it like blinds to info tech info tech is a right. Yeah. Made an
account on that. Yeah. Yeah. Run these stuff. They recently add some features on the tool.
If you go ahead and then I will show you what I, because I subscribed there. I have the access to
that. Go ahead. Yeah. So, so off the initial bat, this is kind of what you see. I guess our deal is
like, okay, how can we turn this into like, like, kind of like you said, like an easier way to
compare it against each other. So for example, this is the, see, you can, like the idea is to have it
just like in one place. So if you wanted to directly download the PDF and see it, you can
directly download to see it from here. See like the lowest bid, see like how much lower it was.
So like, you can see like, okay, these are all the current bidders that bid on this project. You
know, this was 42% lower than the lowest, the other highest bid. So it's like the bidding level,
but then also like the individual item level. So let's see, like, I've been chased this for lower
bid. I want him to sell, say my project is installing fiber rolls. Like I wanted to see
over the course of the past, let's see, like a couple quarters, how much has fiber rolls costs.
And I guess when I was looking at mine, like the tools to like see this information was like really
outdated and really old. And the idea was like, okay, how can we make this just like a simpler,
easier, I guess, application to use than a lot of those. So, so like, I guess one part is like
just the general competitive landscape of it. So let's say I want, I'm grant, I want to,
I'm TPA construction. I want to see like, what is granted bidding on? So you can see from here,
like, what are they bidding on? How often they're winning? What areas are they targeting? And what
areas are they winning? So you can see like, generally, like kind of this, this location of
California or of California and they're, they're bidding, you can see their bids per quarter, and
then also like the pricing position on per individual item. So like, if I was like, if I
was another company trying to figure out how to like, maybe I keep losing bids to grant it, like,
what are they doing that we're doing differently? And how can we kind of adjust our bidding,
I guess, general plan? Something I thought was interesting too, was I talked to another
Steve, Steve, yeah. And he was mentioning how people inflate the mobilization because that's
just upfront. Yeah, but that's uneven bid. So right. Yeah, they do that they call it uneven bids,
they try to get the money in front. And yeah, come on practice for Yeah, so it's kind of funny to see,
like, I guess, right, it's like a egregious, egregiously, it does that practice. But yeah,
you can see like all their bids. And then also, I guess another thing was like, like, how many
companies are also videoing on a similar products? And whereas how often are we actually beating them
out? So the head to head, you can see like, like, how about like a construction or for
and just see general information on that. So yeah, so that's kind of like one layer,
just like, like, making the competitive landscape a little bit easier to manage and
we can pair but then also another part we're thinking about like, the, this part needs a
little bit of work from the ideas like, okay, say say let's, let's say I'm doing another project in
San Francisco, and I'm doing I'm doing a like sidewalk project, I think the idea is that we
want to have some agentic system that will allow us to compare other projects in the areas to what
we're building and then also help draft what you need and also the prices. So say like, I'm
building a sidewalk and it's half a mile sidewalk, we want to say like, okay, I'm going typical.
And then we have like an agentic system that looks against other like listings in the area.
And then add it to the, you have an AI, you have an AI back end API call. Okay. Yeah, yeah. So the
agentic system to basically query for other similar products and more fine items and then
help you build out your services. So like, yeah, that's nice. Okay. And then remove the tree.
Yeah, so it's kind of like, I just questions like that, that can help you generally build
out these bits faster and like also make them smarter and more competitive. Yeah.
So, you know, the construction industry is an old fashioned industry. So yeah, people might have
do these stocks by hand sometimes, but this, they started to get advantage of the technology.
So I do research on AI for construction. So one of the areas that you are showing the value of the
data for businesses and the key for them is, so I'm going to bid on the next project. So does this
tool or service or whatever you provide gives advantage to me for bidding. If they can see that,
they might be interested to you. The only big challenge that I see many times they say,
okay, this is another AI tool. This is they don't trust. So yeah, if you can figure out a way
that a company trusts you, then they would subscribe. So why not? So I pay $100 and then
the $100 is tiny, tiny money compared to everything we do on the operation side.
Yeah. What are you trying to do with this? So how can I help with that? What was your plan for this
one? So what do you want? Yeah. So I mean, it kind of started out as a school project, but as I've
done a little bit more research, I've kind of realized, I don't know, this is something, I mean,
obviously, I think the tricky part here is that there's no really like data that's like, that's
really valuable. And this is all public information that we're like, so there's really nothing to
really stop some of them from like, I guess, we include something pretty similar. And
but I've actually called like a small general contactor in the Bay Area and they mentioned,
oh, yeah, it's something that we're trying to build internally. We just haven't got the time
around to it. And then even I've looked at BitEx before, and I mean, the thing kind of sucks, and
it's like $300 a month. And I've looked at it, it's just like, super basic, like spreadsheet that
you're looking through. So I don't know the moral of it into it. I think there's definitely probably
some a little bit commercial viability, but after, they would take a lot of extra work,
they would take a lot of work, I think, to make it actually good, like you said, to make the
actual test of the work. It's not really like that super, it would take a bunch of work.
And also, I guess something that also was kind of curious about too,
is like there's like a similar company, we're just looking at it.
Like this company doesn't mean they're really similar at Japan time. I'm not sure if you've
heard of them, but they do bidding software. But even their thing doesn't look that good either.
And I think they're kind of like leading and you put this whole like, you know,
a premium group that brings cycle and turnaround. And it seems like they have more traction.
So right now, right now, everyone is trying to do something around the use of AI for
every jobs, not just constructions. So I haven't seen this one pricing intelligence for highway
contracts. So I'm not sure how many customers they have. Maybe they do. I don't know.
You can start to look at businesses. So if you are looking for a business market, I think
the best way is that go and talk to companies who are your direct users.
And then ask them, so would you be able if I put this out for 100 bucks, would you be able to use
it and they might do. So I know that this this info tech company, they look big, so they have a
lot of stuff, but they don't do anything. So that's what I'm saying. Yeah, they don't do much.
The software's the stops they so they send out. They only use their names, nothing else.
Many times I heard this is I heard from my friends. I have friends works for them. So
they buy some of the products from others. So they might come to see your product. So, okay,
this looks good. How about we buy this and we put it in our system of products and they do that.
The things that happened with BitX was the same. So BitX was a company run by someone
for a long, long time. And their only contract was that they collect data. So I'm sure you have
seen their I can show you. Did you see their their platform already? I've looked around like
just free version of both. Yeah, I can see them. Yeah, I can stop sharing. Yeah, I agree.
You need a product. Yeah, so
so they have this system was around for a long time. And the value the good part is that
so when you want to download data, so it's already give you a very easy way to get the data sets you
want. For example, I wanted to go to archive projects, then I select the agencies that I want,
you work with California, I said, for example, I want to go back 2017. Then I have a specific day
proposals with let's see try which one of them doesn't matter. And then there was a call on that
day, there was a project, these are the items you have the access to export the CSV file out of that
project. So it's a history of bidding data very well organized. And I use typically this data
sets for projects that we do from a research perspective. And you can get access to them. So
that's, that's one. But after time, info tech by this. And so they put started some kind of tools
and you can see I haven't used this, you can you can pay $100 and see a basic plan and you can be
$400 and see advanced plan. But I don't know what actually analysis they provide to you.
Would you be able to sell it beyond them? Maybe, maybe you could I don't know. But yeah, companies,
you need to talk to construction companies. That's for sure. And are they doing some of this
stuff internally? Maybe but not at your scale. I guess they do it just download that probably
to excel and then summarize. Right. Anyway, yeah, that makes sense. And I think also, I guess the
thing in the edge of answer or whatever there was a lot of other like, I think something I didn't
realize before there more research was like so many small, like general contractors across
California. I mean, you know, from what I've read a little bit, it's like they've targeted mostly
like companies in the south, like building highways in like Florida, Texas. Yeah. I feel like if you
could get even just a handful of small, like, small companies that have a couple people there,
work in there and you already list have the list of names. So yeah, yeah. So you have all those
companies, you can find their emails, send a demo of what you have. Yeah. And then see how many of
them turn back and reply. And I don't know, you will see. Yeah. From public agencies by these
people also sometimes pay that someone build a tool for them because they also do engineering
estimate. So you know, every project's when goes on a bed. So the agency, the public agencies,
the DOTs, the local agencies who run the project, they did estimate. And this kind of data analysis
helped them also. But would they pay a lot? No, of course not. They will give you small money and
they like to use the products. But that's another option also public side. Yeah, that's kind of
exactly what Steve was saying when he was saying like the, I guess an example was the 520 bridge
and how like the engineer's estimate came way below. So yeah. Oh yeah. Yeah, that's true. And you
know, you know, the, the, when they do this design bid-bid projects, so you, so you do your pricing
today, right? Today is October 29, 2026. Yeah. And I say, for example, I'm bidding for this price.
This is the price that I put for asphalt. But you're talking about the project that gets to the
asphalt three years later. So the price of the three years later, you don't know that right now,
right? So what would they do, you know, so they, they just inflated numbers in a way that they can
estimate. So how much it would cost for me two years later or three years later? Do they have
any mass behind of that? Maybe, I don't know whether they do that or not. But right now,
one of the projects that I'm doing is on the adjustment. So, you know, these agencies offer
price adjustment after the project is awarded. So depends on how much the price based change,
so price, but fuel, how much change you may be able to get money out of those. So then they,
they adjust that. So maybe you can give them historical data. You can look at this. I can
tell you on a history basis over the years, how much you could get if you bid on this or bid on
it or bid on this. Anyway, yeah, good luck with that. So it's a good topic. But yeah, you pick
an old fashioned industry, maybe you can motivate them to do new stuff. Yeah. So kind of curious
too, as Steve mentioned, you were working on like the price investment. I guess this is kind of
what I was thinking about too, was like, oh, if you're working on a project in downtown Seattle
versus like in the middle of nowhere, like the pouring product will cost different prices. So
I guess kind of curious about how like, I don't know, are you guys doing what kind of like the
malls are you doing to, to, yeah, investments or like, what does that look like? So, so, you know,
the projects typically the size is matter. So when you're talking about a million dollar project,
or when you're talking about a billion dollar project. So then I'm talking about a 500 million
dollar projects, even one percentage cost change on that project is huge. Right. So agencies,
so we have a national project, so they pay us half a million dollar to study on how can they
design the contracts in a way that the agencies get benefits and they, the public side. So they
fund the company. How can they study and see how can they save money when they offer these
adjustments? What we did is that we collected a larger scale of data of how, how much the bidder
pay at the time of the bids. And then we look at the prices over time with the fuel, because you
have all those history of data. And there are some indexes, I'm not sure you're aware, there is a
national highway construction index, NHCI. There is another index about the fuel prices.
So when you see, you can, there is a lag, but you can predict five months later, six months later.
And then based on the project characteristics. So for example, we have a project, this is the size of
project. This is how much tonnage of asphalt it's used. This is how much it has still used or whatever.
So then we try to help agencies to make a better decision on the price adjustment class. So the
it's a mathematical analysis. It's not that complicated, but the key would be, can we predict
five months later of price? If we can, now we can protect agencies interest. Based on just the,
based on just fuel and the economic number, there's a major economy factors. And the project location
is also matters. So if you look at agencies like Washington compared to Michigan, they have a totally
different construction costs. And so we look from a public perspective because they fund us
and we want to protect the public side. But I'm sure those companies, so they also know where is
the money and how they can save money and how can they take advantage of the adjustment? Because
if you today, you know that I have a project, this project has 10 tons of asphalt. I bought some of
this stuff today. I know the price is good today. I know that one year later, I can keep some of this
stuff on hand. And then when I get the project to that point, I get the adjustment also, they get
benefits. Otherwise, how they can make a markup of 5% and 10% unless you figure out other ways to
save money, which they do. I see. That's kind of interesting. So companies actually do that.
I guess that makes sense. Why would I buy? Well, the challenge is that they need to have this
intelligence of when to buy stuff, how to store and then how to use. And these bigger giant guys,
these bigger companies, they know this game. They know the portfolio. So they optimize the portfolio
of their projects. They know they have a project in Seattle, which right now doing this, they buy
some there and they know that there is a project coming in Montana we are doing there. So if we
needed help, we would come there today. So they do this business. But what you're doing, I guess
you should target a small cases, small companies to the because those are the folks probably don't
have the resources that these biggest companies have. Yeah. And yeah, so pretty sure that at least
a few of them will be interested. But where they pay, I guess so if you don't price high, why not?
And you should get the trial options. Maybe that's yeah, yeah. I have to do some more thinking
about right. Because I actually do think as a commercial product, it actually has some like
potential work. I think especially like, I mean, I don't not try to make this like a full time job
at all. But like if someone was paying like 20 bucks a month, like, Oh, why not took me a couple
days like a month or two to make so again, definitely think about that down the road. But
I'm also kind of curious, like I was looking online about like some of the work you're doing.
Like, is the goal for a lot of these projects just to have them like, bought out by a bigger company?
Or I guess you're saying like, some of them are funded by public agencies and stuff like that. But
I guess like, what's the like for some of the research that you're doing is the end goal to
have it like, like a private company says like, Oh, like this is a cool product, like I'll buy you
out for X. So you know, then when you've been in your professors, you're doing research for
universities. So you use the university resources, if you want to sell out your product to other
companies out. So there is a process. So universities has a university has a share of that, but you can
sell it out. And some people do that. So they build their company and then they make a product
and then sell the product. But you need you need the university be involved. Otherwise, I can't so
Yeah, is that something that you do or no? Right now? No, right now we don't I don't have any tools
on on market. But I see a lot of examples right now very good. Easy, fast people right now.
Build larger scale tools, but I don't have anything right now. It's a different story.
Some are good at
making connections and sell a stuff some are not I'm too young for that. Anytime. Anytime to be
able to get to the point that I can target market. But I know right now it's a very hot time for
developing agentic system to do some intelligent stuff. The why? I don't know. There should be
someone by it. Yeah, I don't have the time and right and the flexibility of right now
to go for this type of works. But if I have five, 60 days later, maybe, but that time probably
everything change. I don't know maybe. Maybe but that time we don't do research. Maybe there are
tools that can do research. So we'll see. Yeah, I guess the benefit of being a student, right?
Yeah, the public side many times. So you know, the public sides, they found the universities
to make the public because we do public goods. So that's the reason it's not for profit. Many
times it's the public work. So if I do a project for a university, it's a public benefit. Otherwise,
why the money tax of a state of Washington should pay my salary? So it's because I do benefits for
state of South Washington. Otherwise, they don't. Right. Right. Right. Well, you guys are on the you
guys are on your own. So you can sell whatever you want. You can go on the market. You can find buyers
if they pay. And the only part is difficult is that our industry is a little bit slow on taking
new stuff. Unless they really see the lack of something. So for example, if someone built an
AI agentic system that can do a complete bid. I don't know they probably like it. But whether they
trust it, maybe, maybe not. So you can have agent system look at the prices, then come up with a new
price. Put all the items together, prepare the submitted bid, and then just one person tick.
Right. Okay, this looks good. Let's do that. Yeah. Do they do that? I don't know. Do they like it?
Maybe you should see. Yeah, that's kind of direction of how to go in. And I guess especially
yeah, when you're selling hard. Someone definitely would have to look it over for for and I don't
think it was too much. And right now if you're not a big company, you're not a big company.
And right now if you you book it already, so I'm sure if you book it more, you will see that
someone put something. I know that there is a someone, let me see, a company whose entire job is
to promote. So let me see, but what's her name? So it's this one. Let me share my screen.
So her company, so she's a founder of AEC plus tech. So what they do is they, I can find the
company. So their company entire job is that you are coming here and you say, okay, I need a specific
need. Connect me to a someone who provide that something like that. I forgot I saw her, her
presentation somewhere about how can we let me start the company AC tech. Okay. Is that this one's
the same one? This is a conference. I don't know. So something like that. So I'm a contractor. I want
to find a tech solution for bidding. So it gives you a list of name. I'm a contractor. I need
something for my planning. It gives you a list. I'm a contractor. I need something for my
architecture design. So it gives lists of the tools that are available. So the entire idea was
that give you a list of technology and AI, oh, this is the driver. You search, so what do you need?
And then it gives you a list of examples of tools that do those stuff, which I really don't know
who buy this, but there are, you see that there are tools. Yeah, there's a ton of products. Okay,
yeah, that's it. Maybe you should take a look at this one also and see whether they let me
search by doing speeding. So what comes up? I'm not sure how good these are in the bid,
but it looks like there is a melt speed. There is a melt takeoff. There is a
AI power content management platform. There's an AI power construction administration.
Pre-construction. Yeah, there are so many. You see that just by, but how good these are? I don't
know. So let's see one melt bit. What does melt bit do? Book a demo. Oh, you need to book it. I
don't want to do it. So level bit. Oh, it looks like I don't know. DPR, if DPR worked with them,
the DPR is a company that was just today on campus. So I saw them. So they were able to get
some clients if they did. But it looks like you have a historical web app and then you have an
Excel file. So it connects somehow and then save. Even that though, it looks like it's only looked
at great. I don't know. Like that's really the best. I don't know. So this is what I'm going to
think about it. Yeah. Yeah. So that was, I saw that on LinkedIn, AEC tech. So it gives you a list.
And her company is interesting. You pay that gives you options. So that's it. So I'm a user. I pay
$100 that when I search, it gives me a list of available. For more companies to pay more company
to a hundred dollars. I don't know. Seems kind of silly. All right. But yeah. Well, thank you
much for being with me. I just heard a class question too. Is there anyone else that you think
that might be helpful to reach out? I guess regardless of the getting or just like, did you
already talk to Steve? Yeah. Yeah. Yeah. I talked to Steve last week. So you can look at the
construction management department and look at those faculties. I'm not sure any of them
works on this area, but you might find names there. I don't have any other names. Okay. All right.
Yeah. That sounds good. All right. Well, thank you so much for your fun. We appreciate it. Good luck
with that. Yeah. Thank you.
