// Everything the game says. Nothing here is a score, a goal or a promise.
const STAGES=[
 {name:'Nigredo',sub:'what is ending',col:[92,76,140],lite:'#a48fe0',dress:['#4b3d70','#6a5796','#352a54'],wing:['#8f7bd0','#5d4e8c'],line:'It’s dark in here, and nobody is hurrying it.',how:'In Nigredo they dance apart, low and slow, each in their own time.',solo:'In Nigredo it’s danced low and slow.'},
 {name:'Albedo',sub:'washing',col:[206,216,238],lite:'#dbe5fb',dress:['#f4f7fd','#dde6f6','#bccbe8'],wing:['#e9f0ff','#b7cbf2'],line:'Rinsed, and hung out in the moonlight.',how:'In Albedo one moves and the other echoes, like washing on a line.',solo:'In Albedo it’s danced lightly, as if rinsing it.'},
 {name:'Citrinitas',sub:'dawn',col:[236,190,92],lite:'#ffd878',dress:['#f0bb45','#ffd97c','#d6942a'],wing:['#ffe08a','#f4a94a'],line:'Dawn is not noon. Dawn is plenty.',how:'In Citrinitas they turn to face, and mirror each other.',solo:'In Citrinitas it’s danced a little quicker, waking up.'},
 {name:'Rubedo',sub:'handing on',col:[204,70,84],lite:'#ff8d92',dress:['#c8384b','#ea6670','#98233c'],wing:['#ff9088','#de5570'],line:'Red and warm, and not a finish line.',how:'In Rubedo they come close, and dance as one.',solo:'In Rubedo it’s danced warm and whole.'}];

// Ripley's twelve gates. Each one moves the motes in its own way, and is danced with its own kind of movement (alchemy.js)
const GATES=[
 {name:'Calcination',does:'Calcination is for shaking, stamping and getting warm.',flask:'Heat it until whatever won’t last has gone up the chimney.',you:'Something you were carrying has just gone up as sparks. You may never notice which thing it was.'},
 {name:'Solution',does:'Solution is for ripples, twists and melting.',flask:'Everything solid goes soft at the edges and wanders off.',you:'You needn’t hold your shape just now. It knows where you live.'},
 {name:'Separation',does:'Separation is for pushing, slicing and telling this from that.',flask:'The light things float up. The heavy things find the floor.',you:'This is yours, and that never was. Put that down.'},
 {name:'Conjunction',does:'Conjunction is for meeting, wrapping and going round together.',flask:'Two by two, they circle. Joined, and still two.',you:'Go round with somebody for a while. Nobody has to lead.'},
 {name:'Putrefaction',does:'Putrefaction is for sinking, folding and lying about.',flask:'It sinks, it rots, and small mushrooms are delighted.',you:'Leave it alone. It’s doing something, and it isn’t your turn.'},
 {name:'Congelation',does:'Congelation is for stopping, balancing and holding a shape.',flask:'It sets, like frost deciding on a window.',you:'Hold still, for the pleasure of it, and thaw whenever you like.'},
 {name:'Cibation',does:'Cibation is for small helpings: one foot, one finger, one breath.',flask:'One drop. A pause. One more drop.',you:'Small helpings. You’re allowed to be fed.'},
 {name:'Sublimation',does:'Sublimation is for rising, and being let down gently.',flask:'Up it goes as vapour, and down the glass it comes again.',you:'Rise if you’re rising. You’ll be let down gently.'},
 {name:'Fermentation',does:'Fermentation is for hips, hops and silliness.',flask:'It has started to giggle at the bottom.',you:'Something is bubbling. It isn’t a plan. It might be joy.'},
 {name:'Exaltation',does:'Exaltation is for opening wide and taking up room.',flask:'Every speck finds its place in the sunflower.',you:'More fully what you are, which takes no effort at all.'},
 {name:'Multiplication',does:'Multiplication is for doing it again, and passing it along.',flask:'One becomes two becomes four becomes quite a lot of moths.',you:'The same small thing, again. That’s called practice, or play.'},
 {name:'Projection',does:'Projection is for pointing, throwing and giving it away.',flask:'It flies out from the middle and turns nothing into gold.',you:'Give it all away. There’s no less of it afterwards.'}];

// stand: how far right of the middle the faerie dances, where the middle isn't floor
const WORLDS=[
 {id:'glade',name:'Faerie glade'},{id:'still',name:'The still-room',img:'img/still.jpg'},{id:'pool',name:'Lotus pool'},
 {id:'serpent',name:'Serpent ring',img:'img/serpent.jpg'},{id:'heavens',name:'The heavens'},{id:'tarn',name:'The tarn',img:'img/tarn.jpg'},
 {id:'stones',name:'Stone circle'},{id:'wood',name:'Rainbow wood',img:'img/wood.jpg',tall:1},{id:'room',name:'Meeting room',home:'q'},
 {id:'industry',name:'Industry',img:'img/industry.jpg',home:'w'},{id:'spa',name:'The spa',img:'img/spa.jpg',stand:.3},{id:'floor',name:'The dance floor'}];

const KINDS=[['light','Fireflies'],['glitter','Glitter'],['petal','Petals'],['bubble','Bubbles'],['leaf','Leaves'],['glyph','Glyphs'],['moth','Moths'],['star','Stars'],['feather','Feathers']];
const FINGERS=[['breath','A breath','blows them away'],['hum','A hum','calls them in'],['spoon','A spoon','stirs'],['rain','A raindrop','makes rings'],['wand','A wand','leaves sparkles'],['seed','A seed','grows a toadstool']];
const SHAPES=['heart','star','moon','flask','moth','toadstool','lotus','one','mercury','kettle','key','spiral'];

const MANNERS=[
 {id:'loose',name:'Loose',sub:'undone at the edges',lines:['Loosen your jaw. The game can wait.','Close enough is a kind of perfect.','That thread was always going to come out.','Hold it like a kitten or a sandwich.','Your shoulders have been standing to attention. Dismissed.','It’s wonky. So are the best trees.','Do it badly, on purpose, once.','Let one thing stay unfinished. This will do nicely.']},
 {id:'chilled',name:'Chilled',sub:'half the speed, twice the blanket',lines:['There’s no next thing.','The kettle is in charge now.','Nobody is timing this.','Horizontal is a perfectly good direction.','Enough for today. Enough for most days.','The tide will do that. Leave it.','You’ve arrived. It was here.','Slower than that. Lovely.']},
 {id:'queer',name:'Queer',sub:'glitter in the carpet',lines:['Darling, the frogskin was never your colour.','More glitter won’t help. More glitter!','Come as you are, or as someone more sequinned.','Take the work seriously and never solemnly.','You’re not too much. The room was too small.','Chosen family has put a plate by for you.','Camp is just prayer with better lighting.','Two heads, one crown, no hurry.','Somebody danced here so that you could.']},
 {id:'quaker',name:'Quaker',sub:'a gathered hush',lines:['Is it true? Is it kind? Is it time for tea?','A Friend is moved to speak, then thinks better of it.','Mind the Light. It minds you.','Way will open. It may open sideways.','Not every silence wants filling.','We’re content to leave this with the Clerk.','That of God in you says hello to that of God in the toad.','Live adventurously, then have a sit down.','No hats were removed in the making of this silence.']}];

const RAVEN=['Ask me again when you’ve stopped wanting to know.','Yes. No. Look at that moth.','You’re holding the reins of a horse that went home hours ago.','The answer is under the other toadstool.','It was never yours to steer. Nice hat, though.','What if it’s fine?','All the best plans have a hole in them, for the light and the mice.','Somebody bigger has got this. I’ve seen the size of the wings.','Put it down. No, further away than that.','Nobody ever finished the Great Work. The tea was good, though.','I carried a worry for miles once. It turned out to be a bit of string.','Turn every knob. {W} will hold you exactly as close.','You can’t fall out of the everything.','Lead is only gold that isn’t showing off.','The serpent eats its tail and is never full, and never bothered.','There’s a door. It’s open. It isn’t even a door.','Caw. That was the whole message.','What is above is like what is below, and both could do with a nap.','Your worth was settled before you woke up.','You planned for rain, flood and geese. It’s sunny.','Women’s work and child’s play, they called it. Quite right.','Everything you let go of lands somewhere soft.'];

// Said while the hands are off
const GIVEN=['Nothing for you to do.','It goes on without you, kindly.','Still here. Still held.','Somebody else has the wheel.','Breathe in. Or let that happen too.','It changed. You didn’t have to change it.','The world was turning before breakfast.','You’re allowed to only look.','No one is keeping count.','This too, and this, and this.','Rest is also the work.','It was good before you got here, and it’s good that you’re here.'];
const HANDS=['Love','God','Spirit','the Light','the Mystery','the Faeries','Mother Earth','the Friend'];

const LEVERS=[
 ['stopper','Take the stopper out','They were never yours to keep in.'],
 ['mirror','As above, so below','The bottom is now the top’s idea.'],
 ['upside','Turn it upside down','It works just as well this way up.'],
 ['ring','Faerie ring','Don’t step in. Or do, and tell us in a hundred years.'],
 ['tail','Peacock’s tail','Every colour, on its way to being white.'],
 ['foxfire','Foxfire','They trail a little of where they’ve been.'],
 ['lanterns','Hang the lanterns','Somebody will be glad of the light.'],
 ['widder','Stir it widdershins','Against the sun. The sun doesn’t mind.'],
 ['breathe','Let it breathe','In, and out, about four times a minute.'],
 ['wander','Let time wander','It was going to anyway.'],
 ['plan','Plan for every eventuality',''],
 ['control','Take full control',''],
 ['nothing','Do nothing','This one really does nothing. It’s the best one.']];
const PLAN=['Plan A','Plan B','Plan C, if wet','Plan D, if geese','What if it goes wrong','What if it goes right','A spare','A spare for the spare','Contingency (moths)','See also: everything','Plan Z','Plan Z, revised'];
const PLAN_END=['The plans have turned into moths. It’s for the best.','Every eventuality has been let off for the day.','Plan A to Plan Z flew off together. They looked happy.'];
const CONTROL_END=['It slipped off by itself. It always does.','You had it for four seconds. How was it?','Control has been returned to its owner.'];

// id, name, low end, high end, start, and a word for each fifth of the way along
const DIALS=[
 ['fire','Fire under the flask','low','lower',.45,['a memory of warmth','low','low and steady','a slow fire is not a weak one','low, but cheerful']],
 ['weight','Weight','levity','gravity',.5,['off it floats','a bit floaty','neither here nor there','a bit serious','terribly serious']],
 ['wind','Wind','from there','from here',.5,['blowing in from the past','a breeze','not a breath','a breeze, the other way','off to tomorrow']],
 ['pace','Pace','slow','slower',.4,['ordinary','easy','unhurried','geological','is it even moving?']],
 ['plenty','How many','enough','plenty',.5,['a few, and that’s enough','enough','more than enough','an abundance','loaves and fishes']],
 ['hour','Hour','night','night again',.8,['small hours','morning, I think','the middle of it','teatime','dusk, going on stars']],
 ['focus','Focus','sharp','who cares',.0,['clear as a bell','clear enough','soft','softer','who cares?']]];

const FOLDS=['One','Two','Three','Four','Five','Six','Seven','Eight','Nine','Ten','Eleven','Twelve'].map((n,i)=>[i+1,n]);
const FALLS=[['none','Nothing'],['rain','Rain'],['snow','Snow'],['petal','Petals'],['gold','Gold leaf'],['feather','Down']];
const COMPANY=[['faerie','The faeries, dancing'],['moths','Moon moths'],['raven','The raven'],['dove','A white dove'],['finch','A golden finch'],['phoenix','A phoenix'],['stag','The stag'],['toad','A toad'],['snail','A snail'],['serpent','The serpent']];
const GLAMS=[
 {id:'dusk',name:'Velvet dusk',cols:['#a9b8ff','#e8ba60','#c58be0','#f2edf4'],accent:'#e8ba60',ring:[52,37,66]},
 {id:'foxglove',name:'Foxglove',cols:['#f08bc0','#d15a9e','#f7d3e6','#b98af0'],accent:'#f2a0cd',ring:[74,32,62]},
 {id:'moss',name:'Moss',cols:['#a8d86a','#5fb58a','#e6e39a','#8fd6c0'],accent:'#b9d977',ring:[32,54,46]},
 {id:'moon',name:'Moonmilk',cols:['#ffffff','#cfdcf5','#a9bfe8','#e9e4f5'],accent:'#cfdcf5',ring:[48,54,80]},
 {id:'copper',name:'Copper still',cols:['#f0a06a','#e07a48','#ffd9a8','#7fc9b4'],accent:'#f0a878',ring:[76,42,34]},
 {id:'peacock',name:'Peacock',cols:['#2fd0c0','#4a8cf0','#e9c04a','#8a6af0'],accent:'#4fd6c6',ring:[22,52,72]}];
const FLAGS=[
 ['Rainbow',['#e8433f','#f59331','#f7dc46','#3aa655','#3f6fd8','#8b46b8']],['Progress',['#ffffff','#f5a9b8','#5bcefa','#8a5a34','#e8433f','#f7dc46','#3aa655','#8b46b8']],
 ['Trans',['#5bcefa','#f5a9b8','#ffffff','#f5a9b8','#5bcefa']],['Bi',['#e0348c','#a266ac','#4468e0']],['Bear',['#8a4f22','#d98a3a','#f7df7c','#fbe9c6','#ffffff','#8d8d92']],
 ['Lesbian',['#d9532c','#f49a5e','#ffffff','#d272a8','#b03a80']],['Non-binary',['#fcf434','#ffffff','#9c59d1']],['Ace',['#a3a3a8','#ffffff','#a24ac0']],['Pan',['#ff4aa0','#ffd83a','#3ab5ff']]];

// The four drawers: [kind, id, name, what it says]
const DRAWERS={
 loose:[['t','wandering','Let the dials wander','They’ve gone for a walk.'],['t','threads','Loose threads','Everything hangs together, by a thread or two.'],['b','knot','Untie a knot','It only wanted asking.']],
 chilled:[['t','hammock','Hammock','Slung between two trees who don’t mind.'],['t','blanket','Blanket','Tucked in at the edges.'],['b','kettle','Put the kettle on','It’ll boil when it boils.']],
 queer:[['t','bunting','Bunting','Up it goes.'],['t','disco','Mirrorball moon','The moon has had some work done.'],['t','frock','Frock on','It has pockets.'],['t','partner','Dance with someone','Subject to subject.'],['b','glitter','More glitter','You’ll be finding this for years.']],
 quaker:[['t','meeting','Sit in a circle','They settle. Now and then one is moved to stand.'],['t','hush','Gathered silence','Listen.'],['b','light','Hold it in the Light','Held.'],['b','minute','Write a minute','']]};
const MINUTE={what:['the matter of the moths','the proposal to do nothing','the leaking stillness','the future of the biscuit tin','whether the toad may be a member','the hour, and where it went','a concern about concerns'],did:['We heard it with tenderness.','We sat with it, and it sat with us.','Several Friends breathed.','One Friend spoke, briefly, to a chair.','We found we were not ready, and were glad.'],end:['We leave it in better hands.','We’re content to do nothing, wholeheartedly.','We ask the Light to see to it.','We’ll come back to it, or it will come back to us.','We lay it down with thanks.']};

// The shelf: a pinch of each. [name, what it looks like, its colours, what it says]
const SHELF=[
 ['Stardust','star',['#fff3c4','#ffffff'],'Second-hand, as all of it is.'],['Moon-milk','bubble',['#dfe8ff','#ffffff'],'Skimmed.'],['Morning dew','bubble',['#a8e6ef','#d8fbff'],'Collected by nobody in particular.'],
 ['Fern seed','light',['#b7e07a','#7fc46a'],'Said to make you invisible. We can still see you.'],['Salt','glitter',['#ffffff','#dcd8e6'],'What stays.'],['Sulphur','light',['#ffd23f','#ff9a3a'],'What burns, colours and ripens.'],
 ['Quicksilver','bubble',['#cdd3dc','#f4f7fb'],'What flows. Don’t chase it.'],['Rose','petal',['#e0607e','#f6b3c2'],'For no reason.'],['Raven’s feather','feather',['#6b6590','#8f88b8'],'He says you may borrow it.'],
 ['Honey','light',['#ffb52e','#ffd98a'],'Slowly, slowly.'],['A frogskin','leaf',['#5f9e4a','#8cc46a'],'You won’t be needing that.'],['Yesterday','leaf',['#c9a27a','#8d6e55'],'It dissolves nicely.'],
 ['A sigh','feather',['#e9ecf7','#c5cdea'],'There it goes.'],['Someone’s opinion','glyph',['#b0a5bd','#8c8299'],'Barely a trace.'],['Glitter','glitter',['#ff6ad5','#7af0ff','#ffe15a'],'Regret comes later, in the carpet.'],['A pinch of nothing','none',[],'Lovely. You can really taste it.']];
const BREW={a:['Tincture','Cordial','Balm','Vapour','Philtre','Tisane','Syrup','Whisper'],b:['Reluctant','Second-best','Unasked-for','Moonlit','Slightly Fizzy','Forgiven','Misplaced','Barefoot','Perfectly Good','Unhurried'],c:['Thunder','Tuesdays','Moss','Applause','Goose Feathers','Mercy','Lost Buttons','Sunday Afternoon','Elsewhere','Kindness'],
 good:['nothing in particular','looking at','knees, metaphorically','anyone called Friend','the wallpaper','remembering you have feet','geese','giving away','the middle of the night','not finding out']};

const PLANETS=[['Sun',146.83,[0,2,4,7,9]],['Moon',130.81,[0,3,5,7,10]],['Mercury',164.81,[0,2,5,7,9]],['Venus',138.59,[0,4,6,7,11]],['Mars',123.47,[0,1,5,7,8]],['Jupiter',116.54,[0,2,4,7,11]],['Saturn',110,[0,3,5,7,10]]];
const LAYERS=[['bowls','Singing bowls'],['bells','Bells'],['stream','A stream'],['hearth','The hearth'],['wind','Wind in the trees']];

const KNOB=['left-ish','Tuesday','mauve','nearly','B flat','ask a goose','the other one','yes','seven, but gently','further in','it depends','home'];
const BUTTONS=[
 ['Save progress','There wasn’t any. It’s quite safe.'],['Optimise','It was already as good as it gets.'],['Skip to the end','This is it. It’s also the beginning.'],['Are you sure?','No. Isn’t it nice?'],
 ['Check for gold','None in the flask. Have you looked out of the window?'],['Submit','To whom? Oh. Yes. Lovely.'],['Undo everything','Done, and undone, and done.'],['Collect achievements','You have all of them. You were born with them.']];
const LET=['Gone. It wasn’t kept.','Off it goes. You didn’t have to push.','It’s in better hands.','Lighter by exactly that much.','Someone has caught it.','That’s one less thing to carry up the hill.'];
// Rudolf Laban's eight efforts: the name, what it is, and two things it's like, turn about
const EFFORT={f:['Float','light, slow, roundabout','a dandelion clock with no appointments','steam that forgot the kettle'],g:['Glide','light, slow, direct','a swan who knows the way','a letter slid under a door'],d:['Dab','light, quick, direct','icing a very small bun','a wren checking for crumbs'],k:['Flick','light, quick, roundabout','crumbs off a cardigan','a moth changing its mind'],p:['Press','strong, slow, direct','a cat kneading a cushion','a mushroom lifting a paving stone'],w:['Wring','strong, slow, roundabout','a tea towel telling all','ivy hugging an oak'],s:['Slash','strong, quick, roundabout','a cape with opinions','a wet dog, indoors'],u:['Punch','strong, quick, direct','stamping a library book','a full stop, meant']};
